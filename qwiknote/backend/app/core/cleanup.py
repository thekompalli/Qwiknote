# backend/app/core/cleanup.py
import asyncio
import logging
from datetime import datetime
from ..core.redis_client import redis_client
from ..core.storage import storage_handler
from ..config import settings

logger = logging.getLogger(__name__)

class CleanupService:
    def __init__(self):
        self.running = False
        self.task = None
    
    async def start(self):
        """Start the cleanup service"""
        if self.running:
            logger.warning("Cleanup service already running")
            return
        
        self.running = True
        self.task = asyncio.create_task(self._cleanup_loop())
        logger.info("Cleanup service started")
    
    async def stop(self):
        """Stop the cleanup service"""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("Cleanup service stopped")
    
    async def _cleanup_loop(self):
        """Main cleanup loop"""
        while self.running:
            try:
                # Run cleanup tasks
                await self._run_cleanup()
                
                # Wait for next interval
                await asyncio.sleep(settings.CLEANUP_INTERVAL)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in cleanup loop: {e}")
                await asyncio.sleep(60)  # Wait a minute before retrying
    
    async def _run_cleanup(self):
        """Run all cleanup tasks"""
        logger.info("Running cleanup tasks...")
        
        try:
            # Clean up expired notes from Redis
            expired_notes = redis_client.cleanup_expired()
            logger.info(f"Cleaned up {expired_notes} expired notes from Redis")
            
            # Clean up orphaned files (files not referenced by any note)
            await self._cleanup_orphaned_files()
            
            # Clean up old files (older than 7 days)
            old_files = storage_handler.cleanup_old_files(days=7)
            logger.info(f"Cleaned up {old_files} old files from storage")
            
            # Log storage stats
            stats = storage_handler.get_storage_stats()
            logger.info(f"Storage stats: {stats}")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    async def _cleanup_orphaned_files(self):
        """Clean up files that are no longer referenced by any note"""
        try:
            # Get all active notes
            active_notes = redis_client.get_active_notes()
            referenced_files = set()
            
            # Collect all referenced file IDs
            for note_id in active_notes:
                note_data = redis_client.get_note(note_id)
                if note_data and note_data.get('file_info'):
                    file_id = note_data['file_info'].get('file_id')
                    if file_id:
                        referenced_files.add(file_id)
            
            # Check all files in Redis
            cursor = 0
            orphaned_count = 0
            
            while True:
                cursor, keys = redis_client.client.scan(
                    cursor, 
                    match="file:*", 
                    count=100
                )
                
                for key in keys:
                    file_id = key.split(':')[1]
                    if file_id not in referenced_files:
                        # This file is orphaned
                        file_meta = redis_client.client.get(key)
                        if file_meta:
                            try:
                                import ast
                                metadata = ast.literal_eval(file_meta)
                                file_path = metadata.get('path')
                                if file_path:
                                    storage_handler.delete_file(file_path)
                                    redis_client.client.delete(key)
                                    orphaned_count += 1
                            except Exception as e:
                                logger.error(f"Error cleaning orphaned file {file_id}: {e}")
                
                if cursor == 0:
                    break
            
            if orphaned_count > 0:
                logger.info(f"Cleaned up {orphaned_count} orphaned files")
                
        except Exception as e:
            logger.error(f"Error cleaning orphaned files: {e}")

# Global instance
cleanup_service = CleanupService()