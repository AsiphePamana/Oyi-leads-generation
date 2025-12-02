#!/usr/bin/env python3
"""
RENDER PRODUCTION COMPATIBILITY FIXES
Apply these fixes to ensure enhanced email finding works on Render 1GB package
"""

import os
import sys
import logging
import json
import re
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("render_fixes")

def update_render_yaml():
    """Add required environment variables to render.yaml"""
    logger.info("Updating render.yaml with required environment variables...")
    
    render_yaml_path = Path("render.yaml")
    if not render_yaml_path.exists():
        logger.error("render.yaml not found!")
        return False
    
    with open(render_yaml_path, "r") as file:
        content = file.read()
    
    # Check if environment variables already exist
    playwright_path_exists = "PLAYWRIGHT_BROWSERS_PATH" in content
    pythonutf8_exists = "PYTHONUTF8" in content
    node_options_exists = "NODE_OPTIONS" in content
    
    if all([playwright_path_exists, pythonutf8_exists, node_options_exists]):
        logger.info("All required environment variables already exist in render.yaml")
        return True
    
    # Find the last environment variable and add ours after it
    env_vars_to_add = []
    
    if not playwright_path_exists:
        env_vars_to_add.append("""
      - key: PLAYWRIGHT_BROWSERS_PATH
        value: /opt/render/project/.playwright""")
    
    if not pythonutf8_exists:
        env_vars_to_add.append("""
      - key: PYTHONUTF8
        value: "1\"""")
    
    if not node_options_exists:
        env_vars_to_add.append("""
      - key: NODE_OPTIONS
        value: --max_old_space_size=512""")
    
    # Find envVars section and add variables
    if env_vars_to_add:
        # Look for the pattern where environment variables are declared
        env_var_section = re.search(r"(envVars:.*?)(\n\s*[a-zA-Z]+:|\n\s*-\s)", content, re.DOTALL)
        
        if env_var_section:
            # Insert at the end of the envVars section
            insert_position = env_var_section.end(1)
            new_content = content[:insert_position] + "".join(env_vars_to_add) + content[insert_position:]
            
            with open(render_yaml_path, "w") as file:
                file.write(new_content)
            
            logger.info(f"Added {len(env_vars_to_add)} environment variables to render.yaml")
        else:
            logger.error("Could not find envVars section in render.yaml")
            return False
    
    return True

def update_dockerfile():
    """Add required system dependencies to Dockerfile"""
    logger.info("Updating Dockerfile with required system dependencies...")
    
    dockerfile_path = Path("Dockerfile")
    if not dockerfile_path.exists():
        logger.error("Dockerfile not found!")
        return False
    
    with open(dockerfile_path, "r") as file:
        content = file.read()
    
    # Check if dependencies are already installed
    ca_certificates_exists = "ca-certificates" in content
    libgbm1_exists = "libgbm1" in content
    
    if all([ca_certificates_exists, libgbm1_exists]):
        logger.info("All required system dependencies already exist in Dockerfile")
        return True
    
    # Find apt-get install line and add our dependencies
    apt_pattern = r"(RUN\s+apt-get\s+update.*?apt-get\s+install\s+-y\s+)(.*?)(\s*\\?\s*$|\s*&&)"
    apt_match = re.search(apt_pattern, content, re.MULTILINE)
    
    if apt_match:
        deps_to_add = []
        if not ca_certificates_exists:
            deps_to_add.append("ca-certificates")
        if not libgbm1_exists:
            deps_to_add.append("libgbm1")
        
        if deps_to_add:
            existing_deps = apt_match.group(2)
            updated_deps = existing_deps + " \\\n    " + " \\\n    ".join(deps_to_add)
            new_content = content[:apt_match.start(2)] + updated_deps + content[apt_match.end(2):]
            
            with open(dockerfile_path, "w") as file:
                file.write(new_content)
            
            logger.info(f"Added {len(deps_to_add)} system dependencies to Dockerfile")
        else:
            logger.info("No new dependencies needed")
    else:
        logger.error("Could not find apt-get install line in Dockerfile")
        return False
    
    return True

def create_email_source_index_migration():
    """Create migration for adding index on email_source column"""
    logger.info("Creating migration for email_source index...")
    
    migration_dir = Path("migrations/versions")
    if not migration_dir.exists():
        logger.error("migrations/versions directory not found!")
        return False
    
    # Check if we already have the migration
    existing_migrations = list(migration_dir.glob("*_add_email_source_index.py"))
    if existing_migrations:
        logger.info(f"Email source index migration already exists: {existing_migrations[0].name}")
        return True
    
    # Generate a new migration ID
    import uuid
    migration_id = uuid.uuid4().hex[:12]
    
    # Get the latest migration file to find the previous revision
    existing_migrations = list(migration_dir.glob("*.py"))
    previous_revision = None
    
    if existing_migrations:
        for migration in existing_migrations:
            with open(migration, "r") as f:
                content = f.read()
                revision_match = re.search(r"revision\s*=\s*['\"]([a-f0-9]+)['\"]", content)
                if revision_match:
                    previous_revision = revision_match.group(1)
    
    if not previous_revision:
        logger.warning("Could not find previous migration revision, using placeholder")
        previous_revision = "placeholder"
    
    # Create the migration file
    migration_path = migration_dir / f"{migration_id}_add_email_source_index.py"
    
    with open(migration_path, "w") as f:
        f.write(f'''"""Add index to email_source column

Revision ID: {migration_id}
Revises: {previous_revision}
Create Date: 2025-12-02 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '{migration_id}'
down_revision = '{previous_revision}'
branch_labels = None
depends_on = None


def upgrade():
    """Add index to email_source column for better query performance"""
    op.execute("""
    CREATE INDEX IF NOT EXISTS ix_leads_email_source ON leads (email_source);
    """)


def downgrade():
    """Remove index from email_source column"""
    op.execute("""
    DROP INDEX IF EXISTS ix_leads_email_source;
    """)
''')
    
    logger.info(f"Created email source index migration: {migration_path}")
    return True

def add_memory_monitoring():
    """Add memory monitoring to Google Maps scraper"""
    logger.info("Adding memory monitoring to Google Maps scraper...")
    
    scraper_path = Path("app/services/scraping/google_maps_playwright.py")
    if not scraper_path.exists():
        logger.error("Google Maps scraper file not found!")
        return False
    
    with open(scraper_path, "r") as file:
        content = file.read()
    
    # Check if memory monitoring already exists
    if "_check_memory_usage" in content:
        logger.info("Memory monitoring already exists in scraper")
        return True
    
    # Add imports if needed
    import_section_end = content.find("\n\n", content.find("import "))
    
    imports_to_add = []
    if "import psutil" not in content:
        imports_to_add.append("import psutil")
    if "import gc" not in content:
        imports_to_add.append("import gc")
    
    if imports_to_add:
        new_imports = "\n".join(imports_to_add)
        content = content[:import_section_end] + "\n" + new_imports + content[import_section_end:]
    
    # Add memory monitoring method
    class_def_match = re.search(r"class\s+GoogleMapsPlaywrightScraper", content)
    if not class_def_match:
        logger.error("Could not find GoogleMapsPlaywrightScraper class definition")
        return False
    
    # Find the last method in the class
    methods = list(re.finditer(r"^\s{4}async\s+def\s+\w+\(", content, re.MULTILINE))
    if not methods:
        logger.error("Could not find methods in GoogleMapsPlaywrightScraper class")
        return False
    
    last_method = methods[-1]
    # Find the end of the last method by looking for the next method or end of content
    next_method_or_end = content.find("\n    async def ", last_method.end())
    if next_method_or_end == -1:
        next_method_or_end = len(content)
    
    # Add our method after the last method
    memory_method = """
    async def _check_memory_usage(self):
        # Monitor memory usage and take action if too high
        try:
            process = psutil.Process(os.getpid())
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / (1024 * 1024)
            
            # If memory usage is above 80% of 1GB, take action
            if memory_mb > 820:
                logger.warning(f"Memory usage high: {memory_mb:.2f} MB. Performing cleanup.")
                gc.collect()
                
                # If still too high, restart browser
                memory_info = process.memory_info()
                memory_mb = memory_info.rss / (1024 * 1024)
                if memory_mb > 900:
                    logger.warning("Memory critical. Restarting browser.")
                    if self.browser:
                        await self._restart_browser()
            return memory_mb
        except Exception as e:
            logger.error(f"Error checking memory usage: {e}")
            return 0
    
    async def _restart_browser(self):
        # Restart the browser to reduce memory usage
        try:
            if self.browser:
                logger.info("Closing browser to free memory")
                await self.browser.close()
                self.browser = None
                
            # Force garbage collection
            gc.collect()
            
            # Restart browser
            logger.info("Restarting browser")
            await self._init_browser()
            logger.info("Browser restarted successfully")
        except Exception as e:
            logger.error(f"Error restarting browser: {e}")
"""
    
    content = content[:next_method_or_end] + memory_method + content[next_method_or_end:]
    
    # Add memory check calls to key methods
    for method_name in ["_find_email_from_website", "enrich_with_email"]:
        method_pattern = rf"async\s+def\s+{method_name}\("
        method_match = re.search(method_pattern, content)
        
        if method_match:
            # Find the start of the method body (after the first line ending)
            method_body_start = content.find("\n", method_match.end()) + 1
            
            # Add memory check at start of method
            memory_check = "        # Check memory usage\n        await self._check_memory_usage()\n"
            content = content[:method_body_start] + memory_check + content[method_body_start:]
    
    # Write updated content back to file
    with open(scraper_path, "w") as file:
        file.write(content)
    
    logger.info("Added memory monitoring to Google Maps scraper")
    return True

def add_concurrency_limiting():
    """Add concurrency limiting to email finding methods"""
    logger.info("Adding concurrency limiting to email finding...")
    
    scraper_path = Path("app/services/scraping/google_maps_playwright.py")
    if not scraper_path.exists():
        logger.error("Google Maps scraper file not found!")
        return False
    
    with open(scraper_path, "r") as file:
        content = file.read()
    
    # Check if concurrency limiting already exists
    if "email_finding_semaphore" in content:
        logger.info("Concurrency limiting already exists in scraper")
        return True
    
    # Add semaphore declaration at the class level
    class_def_match = re.search(r"class\s+GoogleMapsPlaywrightScraper", content)
    if not class_def_match:
        logger.error("Could not find GoogleMapsPlaywrightScraper class definition")
        return False
    
    # Find the __init__ method
    init_match = re.search(r"^\s{4}def\s+__init__\(", content, re.MULTILINE)
    if not init_match:
        logger.error("Could not find __init__ method in GoogleMapsPlaywrightScraper class")
        return False
    
    # Find the end of the __init__ method declarations (before the first blank line)
    init_end = content.find("\n\n", init_match.end())
    if init_end == -1:
        logger.error("Could not determine end of __init__ method")
        return False
    
    # Add semaphore initialization
    semaphore_init = "\n        # Semaphore to limit concurrent operations\n        self.email_finding_semaphore = asyncio.Semaphore(3)\n"
    content = content[:init_end] + semaphore_init + content[init_end:]
    
    # Wrap enrich_with_email method with semaphore
    enrich_method_match = re.search(r"async\s+def\s+enrich_with_email\(", content)
    if not enrich_method_match:
        logger.error("Could not find enrich_with_email method")
        return False
    
    # Find the start of the method body (after the first line ending)
    method_body_start = content.find("\n", enrich_method_match.end()) + 1
    
    # Add semaphore wrapping
    semaphore_wrap = "        # Limit concurrent operations\n        async with self.email_finding_semaphore:\n"
    
    # Add indentation to the entire method body
    lines = content[method_body_start:].split("\n")
    indented_lines = []
    
    # Find the end of this method
    end_line_index = 0
    for i, line in enumerate(lines):
        if i > 0 and (not line.startswith(" ") or line.startswith("    async def")):
            end_line_index = i
            break
    
    # If we didn't find the end, use all lines
    if end_line_index == 0:
        end_line_index = len(lines)
    
    # Indent all method body lines
    for i in range(0, end_line_index):
        if lines[i].strip():  # If not an empty line
            indented_lines.append("    " + lines[i])
        else:
            indented_lines.append(lines[i])
    
    # Join the indented lines
    indented_body = "\n".join(indented_lines[:end_line_index])
    
    # Combine everything
    new_content = content[:method_body_start] + semaphore_wrap + indented_body + "\n" + "\n".join(lines[end_line_index:])
    
    # Write updated content back to file
    with open(scraper_path, "w") as file:
        file.write(new_content)
    
    logger.info("Added concurrency limiting to email finding methods")
    return True

def update_websocket_manager():
    """Add keepalive to WebSocket connection manager"""
    logger.info("Updating WebSocket connection manager with keepalive...")
    
    ws_path = Path("app/core/websocket.py")
    if not ws_path.exists():
        logger.error("WebSocket connection manager file not found!")
        return False
    
    with open(ws_path, "r") as file:
        content = file.read()
    
    # Check if keepalive already exists
    if "keepalive" in content.lower():
        logger.info("WebSocket keepalive already exists")
        return True
    
    # Add keepalive handling to connection manager
    class_def_match = re.search(r"class\s+ConnectionManager", content)
    if not class_def_match:
        logger.error("Could not find ConnectionManager class definition")
        return False
    
    # Find the broadcast method to add keepalive support after it
    broadcast_match = re.search(r"async\s+def\s+broadcast\(", content)
    if not broadcast_match:
        logger.error("Could not find broadcast method")
        return False
    
    # Find the end of the broadcast method
    end_of_broadcast = content.find("\n    async def", broadcast_match.end())
    if end_of_broadcast == -1:
        end_of_broadcast = len(content)
    
    # Add keepalive method after broadcast
    keepalive_method = """
    async def start_keepalive(self, websocket: WebSocket):
        # Start keepalive pings for a WebSocket connection
        if not hasattr(self, '_keepalive_tasks'):
            self._keepalive_tasks = {}
            
        # Cancel existing keepalive task if any
        if websocket in self._keepalive_tasks:
            self._keepalive_tasks[websocket].cancel()
            
        # Create a new keepalive task
        self._keepalive_tasks[websocket] = asyncio.create_task(self._keepalive_loop(websocket))
    
    async def _keepalive_loop(self, websocket: WebSocket):
        # Send periodic keepalive pings to prevent timeout
        try:
            while True:
                # Send a ping every 30 seconds
                await asyncio.sleep(30)
                try:
                    if websocket in self.active_connections:
                        await websocket.send_json({"type": "keepalive", "time": time.time()})
                except Exception as e:
                    logger.error(f"Error sending keepalive: {e}")
                    break
        except asyncio.CancelledError:
            # Task was cancelled, which is fine
            pass
        except Exception as e:
            logger.error(f"Keepalive task error: {e}")
    
    async def stop_keepalive(self, websocket: WebSocket):
        # Stop keepalive pings for a WebSocket connection
        if hasattr(self, '_keepalive_tasks') and websocket in self._keepalive_tasks:
            self._keepalive_tasks[websocket].cancel()
            del self._keepalive_tasks[websocket]
"""
    
    content = content[:end_of_broadcast] + keepalive_method + content[end_of_broadcast:]
    
    # Add necessary imports
    import_section_end = content.find("\n\n", content.find("import "))
    
    imports_to_add = []
    if "import time" not in content:
        imports_to_add.append("import time")
    
    if imports_to_add:
        new_imports = "\n".join(imports_to_add)
        content = content[:import_section_end] + "\n" + new_imports + content[import_section_end:]
    
    # Modify connect method to start keepalive
    connect_match = re.search(r"async\s+def\s+connect\(", content)
    if connect_match:
        # Find the end of the connect method body
        connect_body_end = content.find("\n        return websocket", connect_match.end())
        if connect_body_end != -1:
            # Add keepalive start before returning
            keepalive_start = "\n        # Start keepalive pings\n        await self.start_keepalive(websocket)"
            content = content[:connect_body_end] + keepalive_start + content[connect_body_end:]
    
    # Modify disconnect method to stop keepalive
    disconnect_match = re.search(r"def\s+disconnect\(", content)
    if disconnect_match:
        # Find the end of the disconnect method body
        disconnect_body_end = content.find("\n        self.active_connections.remove(websocket)", disconnect_match.end())
        if disconnect_body_end != -1:
            # Add keepalive stop after removing from connections
            keepalive_stop = "\n        # Stop keepalive pings\n        await self.stop_keepalive(websocket)"
            content = content[:disconnect_body_end] + content[disconnect_body_end:disconnect_body_end+40] + keepalive_stop + content[disconnect_body_end+40:]
    
    # Write updated content back to file
    with open(ws_path, "w") as file:
        file.write(content)
    
    logger.info("Added keepalive to WebSocket connection manager")
    return True

def run_all_fixes():
    """Run all Render production compatibility fixes"""
    print("="*70)
    print("🚀 APPLYING RENDER PRODUCTION COMPATIBILITY FIXES")
    print("="*70)
    
    results = {
        "render_yaml": update_render_yaml(),
        "dockerfile": update_dockerfile(),
        "email_source_index": create_email_source_index_migration(),
        "memory_monitoring": add_memory_monitoring(),
        "concurrency_limiting": add_concurrency_limiting(),
        "websocket_keepalive": update_websocket_manager()
    }
    
    print("\n" + "="*70)
    print("📊 RESULTS")
    print("="*70)
    
    all_successful = True
    for fix_name, result in results.items():
        status = "✅ SUCCESS" if result else "❌ FAILED"
        print(f"{status}: {fix_name}")
        if not result:
            all_successful = False
    
    print("\n" + "="*70)
    if all_successful:
        print("✅ ALL FIXES APPLIED SUCCESSFULLY")
        print("The enhanced email finding solution is now optimized for Render's 1GB package")
    else:
        print("⚠️  SOME FIXES FAILED TO APPLY")
        print("Review the logs above and apply the remaining fixes manually")
    
    print("="*70)

if __name__ == "__main__":
    run_all_fixes()
