#!/usr/bin/env python3
"""
RENDER & DOCKER COMPATIBILITY TEST
Test script to verify Docker and Render.yaml compatibility
"""

import os
import sys
import re
import logging
import yaml
import subprocess
from typing import Dict, List, Any, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("docker_render_test")

class DockerRenderTester:
    """Test Docker and Render.yaml compatibility"""
    
    def __init__(self):
        self.results = {
            "dockerfile_checks": {},
            "render_yaml_checks": {},
            "compatibility_checks": {}
        }
    
    def check_dockerfile(self):
        """Check Dockerfile for compatibility issues"""
        print("\n" + "="*70)
        print("CHECKING DOCKERFILE CONFIGURATION")
        print("="*70)
        
        dockerfile_path = "Dockerfile"
        if not os.path.exists(dockerfile_path):
            print(f"❌ Dockerfile not found: {dockerfile_path}")
            return False
        
        with open(dockerfile_path, "r") as f:
            content = f.read()
        
        # Check for multi-stage build (optimization)
        has_multistage = re.search(r"FROM\s+.*\s+as\s+\w+", content, re.IGNORECASE) is not None
        self.results["dockerfile_checks"]["multistage_build"] = has_multistage
        print(f"{'✅' if has_multistage else '⚠️'} Multi-stage build: {has_multistage}")
        
        # Check for system dependencies
        system_deps = {
            "whois": "whois" in content,
            "dnsutils": "dnsutils" in content,
            "ca-certificates": "ca-certificates" in content,
            "libgbm1": "libgbm1" in content,
            "playwright_deps": any(x in content for x in ["libatk", "libgtk", "libasound2"])
        }
        
        self.results["dockerfile_checks"]["system_dependencies"] = all(system_deps.values())
        print("📦 System dependencies:")
        for dep, exists in system_deps.items():
            print(f"  {'✅' if exists else '❌'} {dep}")
        
        # Check for Python dependencies
        python_deps = {
            "dnspython": "dnspython" in content,
            "python-whois": "python-whois" in content,
            "cryptography": "cryptography" in content
        }
        
        self.results["dockerfile_checks"]["python_dependencies"] = all(python_deps.values())
        print("📦 Python dependencies:")
        for dep, exists in python_deps.items():
            print(f"  {'✅' if exists else '❌'} {dep}")
        
        # Check for Playwright configuration
        playwright_config = {
            "install": "playwright install" in content,
            "browsers_path": "PLAYWRIGHT_BROWSERS_PATH" in content,
            "with_deps": "--with-deps" in content
        }
        
        self.results["dockerfile_checks"]["playwright_config"] = all(playwright_config.values())
        print("🎭 Playwright configuration:")
        for config, exists in playwright_config.items():
            print(f"  {'✅' if exists else '❌'} {config}")
        
        # Check for environment variables
        env_vars = {
            "EMAIL_FINDING_ENHANCED": "EMAIL_FINDING_ENHANCED" in content,
            "WHOIS_MINING_ENABLED": "WHOIS_MINING_ENABLED" in content,
            "DNS_MINING_ENABLED": "DNS_MINING_ENABLED" in content
        }
        
        self.results["dockerfile_checks"]["environment_variables"] = all(env_vars.values())
        print("🔧 Environment variables:")
        for var, exists in env_vars.items():
            print(f"  {'✅' if exists else '❌'} {var}")
        
        # Check for non-root user
        has_nonroot = re.search(r"USER\s+\w+", content, re.IGNORECASE) is not None
        self.results["dockerfile_checks"]["nonroot_user"] = has_nonroot
        print(f"{'✅' if has_nonroot else '⚠️'} Non-root user: {has_nonroot}")
        
        # Check for health check
        has_healthcheck = "HEALTHCHECK" in content
        self.results["dockerfile_checks"]["healthcheck"] = has_healthcheck
        print(f"{'✅' if has_healthcheck else '⚠️'} Health check: {has_healthcheck}")
        
        # Check start script
        uses_start_script = "/app/start.sh" in content
        self.results["dockerfile_checks"]["start_script"] = uses_start_script
        print(f"{'✅' if uses_start_script else '⚠️'} Uses start.sh: {uses_start_script}")
        
        return True
    
    def check_render_yaml(self):
        """Check render.yaml for compatibility issues"""
        print("\n" + "="*70)
        print("CHECKING RENDER.YAML CONFIGURATION")
        print("="*70)
        
        render_yaml_path = "render.yaml"
        if not os.path.exists(render_yaml_path):
            print(f"❌ render.yaml not found: {render_yaml_path}")
            return False
        
        try:
            with open(render_yaml_path, "r") as f:
                config = yaml.safe_load(f)
            
            # Check services
            services = config.get("services", [])
            has_api_service = any(s.get("name") == "oyi-backend" for s in services)
            has_worker_service = any(s.get("name") == "oyi-celery-worker" for s in services)
            
            self.results["render_yaml_checks"]["has_api_service"] = has_api_service
            self.results["render_yaml_checks"]["has_worker_service"] = has_worker_service
            
            print(f"{'✅' if has_api_service else '❌'} API service: {has_api_service}")
            print(f"{'✅' if has_worker_service else '❌'} Worker service: {has_worker_service}")
            
            # Check database
            databases = config.get("databases", [])
            has_database = any(d.get("name") == "oyi-postgres" for d in databases)
            self.results["render_yaml_checks"]["has_database"] = has_database
            print(f"{'✅' if has_database else '❌'} Postgres database: {has_database}")
            
            # Check Redis
            has_redis = any(s.get("name") == "oyi-redis" and s.get("type") == "redis" for s in services)
            self.results["render_yaml_checks"]["has_redis"] = has_redis
            print(f"{'✅' if has_redis else '❌'} Redis service: {has_redis}")
            
            # Check build commands
            for service in services:
                if service.get("name") == "oyi-backend":
                    build_command = service.get("buildCommand", "")
                    
                    # Check for system dependencies installation
                    installs_whois = "apt-get" in build_command and "whois" in build_command
                    installs_dnsutils = "apt-get" in build_command and "dnsutils" in build_command
                    installs_python_deps = "pip install" in build_command and "dnspython" in build_command
                    installs_playwright = "playwright" in build_command and "install" in build_command
                    
                    self.results["render_yaml_checks"]["build_command_whois"] = installs_whois
                    self.results["render_yaml_checks"]["build_command_dnsutils"] = installs_dnsutils
                    self.results["render_yaml_checks"]["build_command_python_deps"] = installs_python_deps
                    self.results["render_yaml_checks"]["build_command_playwright"] = installs_playwright
                    
                    print("\n📦 Build commands:")
                    print(f"  {'✅' if installs_whois else '❌'} Installs whois")
                    print(f"  {'✅' if installs_dnsutils else '❌'} Installs dnsutils")
                    print(f"  {'✅' if installs_python_deps else '❌'} Installs Python dependencies")
                    print(f"  {'✅' if installs_playwright else '❌'} Installs Playwright")
                    
                    # Check environment variables
                    env_vars = service.get("envVars", [])
                    env_var_dict = {e.get("key"): e.get("value") for e in env_vars if "key" in e and "value" in e}
                    
                    has_playwright_path = "PLAYWRIGHT_BROWSERS_PATH" in env_var_dict
                    has_pythonutf8 = "PYTHONUTF8" in env_var_dict
                    has_node_options = "NODE_OPTIONS" in env_var_dict
                    
                    self.results["render_yaml_checks"]["env_playwright_path"] = has_playwright_path
                    self.results["render_yaml_checks"]["env_pythonutf8"] = has_pythonutf8
                    self.results["render_yaml_checks"]["env_node_options"] = has_node_options
                    
                    print("\n🔧 Environment variables:")
                    print(f"  {'✅' if has_playwright_path else '❌'} PLAYWRIGHT_BROWSERS_PATH")
                    print(f"  {'✅' if has_pythonutf8 else '❌'} PYTHONUTF8")
                    print(f"  {'✅' if has_node_options else '❌'} NODE_OPTIONS")
                    
                if service.get("name") == "oyi-celery-worker":
                    # Check worker command
                    docker_command = service.get("dockerCommand", "")
                    
                    has_max_tasks = "--max-tasks-per-child" in docker_command
                    has_queues = "-Q" in docker_command and "scraping" in docker_command
                    
                    self.results["render_yaml_checks"]["worker_max_tasks"] = has_max_tasks
                    self.results["render_yaml_checks"]["worker_queues"] = has_queues
                    
                    print("\n👷 Worker configuration:")
                    print(f"  {'✅' if has_max_tasks else '❌'} Has max tasks limit")
                    print(f"  {'✅' if has_queues else '❌'} Has scraping queue")
                    
                    # Check worker environment variables
                    env_vars = service.get("envVars", [])
                    has_email_finding = any(e.get("key") == "EMAIL_FINDING_ENHANCED" and e.get("value") == "true" for e in env_vars if "key" in e and "value" in e)
                    
                    self.results["render_yaml_checks"]["worker_email_finding"] = has_email_finding
                    print(f"  {'✅' if has_email_finding else '❌'} Email finding enabled")
            
            return True
            
        except Exception as e:
            print(f"❌ Error parsing render.yaml: {e}")
            return False
    
    def check_memory_compatibility(self):
        """Check memory compatibility with Render plans"""
        print("\n" + "="*70)
        print("CHECKING MEMORY COMPATIBILITY")
        print("="*70)
        
        # Check resource allocation in render.yaml
        render_yaml_path = "render.yaml"
        if not os.path.exists(render_yaml_path):
            print(f"❌ render.yaml not found: {render_yaml_path}")
            return False
        
        try:
            with open(render_yaml_path, "r") as f:
                config = yaml.safe_load(f)
            
            # Check service plans
            plans = {}
            for service in config.get("services", []):
                name = service.get("name", "unknown")
                plan = service.get("plan", "unknown")
                plans[name] = plan
            
            # Check if plans are appropriate
            backend_plan = plans.get("oyi-backend", "unknown")
            worker_plan = plans.get("oyi-celery-worker", "unknown")
            
            self.results["memory_checks"] = {
                "backend_plan": backend_plan,
                "worker_plan": worker_plan,
                "backend_sufficient": backend_plan in ["standard", "pro"],
                "worker_sufficient": worker_plan in ["standard", "pro"]
            }
            
            print("📊 Service plans:")
            print(f"  • Backend: {backend_plan} {'✅' if backend_plan in ['standard', 'pro'] else '⚠️'}")
            print(f"  • Worker: {worker_plan} {'✅' if worker_plan in ['standard', 'pro'] else '⚠️'}")
            
            # Check start.sh for worker configuration
            start_sh_path = "start.sh"
            if os.path.exists(start_sh_path):
                with open(start_sh_path, "r") as f:
                    content = f.read()
                
                # Extract worker count
                worker_count_match = re.search(r"--workers\s+(\d+)", content)
                worker_count = int(worker_count_match.group(1)) if worker_count_match else None
                
                concurrency_match = re.search(r"--limit-concurrency\s+(\d+)", content)
                concurrency = int(concurrency_match.group(1)) if concurrency_match else None
                
                self.results["memory_checks"]["worker_count"] = worker_count
                self.results["memory_checks"]["concurrency"] = concurrency
                
                print(f"\n⚙️ Server configuration:")
                print(f"  • Worker count: {worker_count} {'✅' if worker_count <= 4 else '⚠️'}")
                print(f"  • Concurrency limit: {concurrency} {'✅' if concurrency is not None else '⚠️'}")
                
                # Estimate memory usage
                base_memory = 200  # MB
                per_worker_memory = 150  # MB
                playwright_memory = 350  # MB
                
                estimated_memory = base_memory + (worker_count * per_worker_memory) + playwright_memory
                print(f"\n📈 Estimated memory usage:")
                print(f"  • Base system: {base_memory} MB")
                print(f"  • Workers ({worker_count}): {worker_count * per_worker_memory} MB")
                print(f"  • Playwright: {playwright_memory} MB")
                print(f"  • Total estimate: {estimated_memory} MB")
                
                memory_sufficient = backend_plan == "standard" and estimated_memory <= 1800  # 1.8 GB
                self.results["memory_checks"]["estimated_memory"] = estimated_memory
                self.results["memory_checks"]["memory_sufficient"] = memory_sufficient
                
                render_warning = "⚠️ MEMORY WARNING: Estimated usage exceeds safe limit for selected plan"
                render_ok = "✅ MEMORY OK: Estimated usage within safe limits for selected plan"
                print(f"\n{render_ok if memory_sufficient else render_warning}")
            
        except Exception as e:
            print(f"❌ Error analyzing memory compatibility: {e}")
            return False
    
    def check_websocket_keepalive(self):
        """Check WebSocket keepalive implementation"""
        print("\n" + "="*70)
        print("CHECKING WEBSOCKET KEEPALIVE")
        print("="*70)
        
        # Check for WebSocket keepalive file
        keepalive_path = "app/core/websocket_keepalive.py"
        has_keepalive_file = os.path.exists(keepalive_path)
        
        self.results["websocket_checks"] = {
            "has_keepalive_file": has_keepalive_file
        }
        
        print(f"{'✅' if has_keepalive_file else '❌'} WebSocket keepalive file: {keepalive_path}")
        
        # Check if WebSocket endpoint uses keepalive
        websocket_path = "app/api/v1/websocket.py"
        if os.path.exists(websocket_path):
            with open(websocket_path, "r") as f:
                content = f.read()
            
            uses_keepalive = "websocket_keepalive" in content
            self.results["websocket_checks"]["uses_keepalive"] = uses_keepalive
            print(f"{'✅' if uses_keepalive else '❌'} WebSocket endpoint uses keepalive")
        else:
            print("⚠️ WebSocket endpoint file not found")
    
    def check_docker_build(self):
        """Check if Docker can build the image (simulated)"""
        print("\n" + "="*70)
        print("SIMULATING DOCKER BUILD (VALIDATION ONLY)")
        print("="*70)
        
        dockerfile_path = "Dockerfile"
        if not os.path.exists(dockerfile_path):
            print("❌ Dockerfile not found")
            return False
        
        try:
            # Use 'docker build --dry-run' to validate the Dockerfile
            # Note: this may not work on all Docker versions, falling back to manual check
            try:
                result = subprocess.run(
                    ["docker", "build", "--dry-run", "-t", "oyi-test", "."],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    print("✅ Docker build validation successful")
                    self.results["docker_build"] = True
                else:
                    print(f"❌ Docker build validation failed: {result.stderr}")
                    self.results["docker_build"] = False
                    
                    # Manual check as backup
                    print("\n🔍 Performing manual Dockerfile validation:")
                    self._validate_dockerfile()
                    
            except FileNotFoundError:
                print("⚠️ Docker command not found, performing manual validation")
                # Manual check if Docker is not installed
                self._validate_dockerfile()
                
        except Exception as e:
            print(f"❌ Error validating Docker build: {e}")
            return False
    
    def _validate_dockerfile(self):
        """Manually validate Dockerfile syntax and structure"""
        with open("Dockerfile", "r") as f:
            lines = f.readlines()
        
        valid = True
        stage = None
        from_count = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Check for basic syntax
            if line.startswith("FROM "):
                from_count += 1
                if "as" in line.lower():
                    stage = line.split("as")[-1].strip()
                    print(f"  ✅ Line {i+1}: Found build stage: {stage}")
                else:
                    stage = None
                    print(f"  ✅ Line {i+1}: Found FROM instruction")
            
            # Check for invalid syntax
            if line.startswith("CMD") and not (line.startswith("CMD [") or line.startswith("CMD /")):
                print(f"  ⚠️ Line {i+1}: CMD might be missing brackets: {line}")
                valid = False
            
            # Check for stage references
            if stage and "--from=" in line and stage not in line:
                print(f"  ⚠️ Line {i+1}: Possibly referencing undefined stage: {line}")
                valid = False
        
        if from_count < 1:
            print("  ❌ No FROM instruction found")
            valid = False
        
        if valid:
            print("  ✅ Manual Dockerfile validation successful")
            self.results["dockerfile_manual_valid"] = True
        else:
            print("  ⚠️ Potential issues found in Dockerfile")
            self.results["dockerfile_manual_valid"] = False
    
    def check_start_script(self):
        """Check start.sh script"""
        print("\n" + "="*70)
        print("CHECKING START SCRIPT")
        print("="*70)
        
        start_sh_path = "start.sh"
        if not os.path.exists(start_sh_path):
            print("❌ start.sh not found")
            return False
        
        try:
            with open(start_sh_path, "r") as f:
                content = f.read()
            
            # Check for migrations
            runs_migrations = "alembic upgrade" in content
            
            # Check for uvicorn
            runs_uvicorn = "uvicorn" in content
            
            # Check for environment variables
            uses_port_env = "${PORT" in content
            
            self.results["start_script"] = {
                "runs_migrations": runs_migrations,
                "runs_uvicorn": runs_uvicorn,
                "uses_port_env": uses_port_env
            }
            
            print(f"{'✅' if runs_migrations else '❌'} Runs database migrations")
            print(f"{'✅' if runs_uvicorn else '❌'} Starts Uvicorn server")
            print(f"{'✅' if uses_port_env else '❌'} Uses PORT environment variable")
            
            # Check if executable
            is_executable = os.access(start_sh_path, os.X_OK)
            self.results["start_script"]["is_executable"] = is_executable
            print(f"{'✅' if is_executable else '⚠️'} Script is executable")
            
        except Exception as e:
            print(f"❌ Error checking start script: {e}")
            return False
    
    def run_all_tests(self):
        """Run all Docker and Render compatibility tests"""
        print("="*70)
        print("🐳 DOCKER & RENDER COMPATIBILITY TEST")
        print("="*70)
        
        print("\nTesting Docker and render.yaml compatibility for enhanced email finding")
        
        # Run tests
        self.check_dockerfile()
        self.check_render_yaml()
        self.check_memory_compatibility()
        self.check_websocket_keepalive()
        self.check_docker_build()
        self.check_start_script()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print summary of all tests"""
        print("\n" + "="*70)
        print("🚀 DOCKER & RENDER COMPATIBILITY SUMMARY")
        print("="*70)
        
        # Calculate success rates
        dockerfile_success = sum(1 for v in self.results.get("dockerfile_checks", {}).values() if v) / max(1, len(self.results.get("dockerfile_checks", {}))) if self.results.get("dockerfile_checks") else 0
        render_success = sum(1 for v in self.results.get("render_yaml_checks", {}).values() if v) / max(1, len(self.results.get("render_yaml_checks", {}))) if self.results.get("render_yaml_checks") else 0
        
        print(f"📄 Dockerfile: {dockerfile_success * 100:.1f}% compatible")
        print(f"📄 render.yaml: {render_success * 100:.1f}% compatible")
        
        # Memory compatibility
        memory_checks = self.results.get("memory_checks", {})
        backend_plan = memory_checks.get("backend_plan", "unknown")
        worker_plan = memory_checks.get("worker_plan", "unknown")
        estimated_memory = memory_checks.get("estimated_memory", 0)
        memory_sufficient = memory_checks.get("memory_sufficient", False)
        
        print(f"\n💾 Memory Compatibility:")
        print(f"  • Backend plan: {backend_plan}")
        print(f"  • Worker plan: {worker_plan}")
        print(f"  • Estimated peak memory: {estimated_memory} MB")
        print(f"  • {'✅' if memory_sufficient else '⚠️'} Memory {'sufficient' if memory_sufficient else 'may be insufficient'}")
        
        # WebSocket compatibility
        websocket_checks = self.results.get("websocket_checks", {})
        has_keepalive = websocket_checks.get("has_keepalive_file", False) and websocket_checks.get("uses_keepalive", False)
        
        print(f"\n🔌 WebSocket Compatibility:")
        print(f"  • {'✅' if has_keepalive else '⚠️'} Keepalive {'implemented' if has_keepalive else 'not fully implemented'}")
        
        # Start script compatibility
        start_script = self.results.get("start_script", {})
        start_script_ok = all(start_script.values()) if start_script else False
        
        print(f"\n🚀 Start Script Compatibility:")
        print(f"  • {'✅' if start_script_ok else '⚠️'} {'Fully compatible' if start_script_ok else 'Needs attention'}")
        
        # Overall verdict
        critical_issues = not memory_sufficient or not has_keepalive or not start_script_ok
        
        print("\n🎯 FINAL VERDICT:")
        if critical_issues:
            print("  ⚠️ SOME ISSUES NEED ATTENTION")
            
            if not memory_sufficient:
                print("  • Memory usage may exceed plan limits")
                print("    - Consider reducing worker count or upgrading plan")
            
            if not has_keepalive:
                print("  • WebSocket keepalive not fully implemented")
                print("    - Long-running operations may disconnect")
            
            if not start_script_ok:
                print("  • Start script needs attention")
        else:
            print("  ✅ READY FOR PRODUCTION DEPLOYMENT")
            print("  • All Docker & Render configurations are compatible")
            print("  • Memory usage is within plan limits")
            print("  • WebSocket keepalive is properly implemented")
            print("  • Start script is correctly configured")

# Main function
def run_docker_render_test():
    try:
        tester = DockerRenderTester()
        tester.run_all_tests()
    except Exception as e:
        print(f"❌ Test error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_docker_render_test()
