"""
PyTest Configuration for HIL Automation Tests
"""

import pytest
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))


def pytest_configure(config):
    """Configure pytest"""
    # Register custom markers
    config.addinivalue_line(
        "markers", "openloop: Open loop tests"
    )
    config.addinivalue_line(
        "markers", "closedloop: Closed loop tests"
    )
    config.addinivalue_line(
        "markers", "aeb: AEB functionality tests"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that run slowly"
    )
    config.addinivalue_line(
        "markers", "hardware: Tests requiring hardware connection"
    )


@pytest.fixture(scope="session")
def config_path():
    """Provide path to configuration file"""
    return "config/hil_config.yaml"


@pytest.fixture(scope="session")
def test_results_dir():
    """Create and provide test results directory"""
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)
    
    # Create subdirectories
    (results_dir / "logs").mkdir(exist_ok=True)
    (results_dir / "reports").mkdir(exist_ok=True)
    (results_dir / "measurements").mkdir(exist_ok=True)
    
    return results_dir


@pytest.fixture(scope="function")
def logger(request):
    """Provide logger for tests"""
    test_name = request.node.name
    logger = logging.getLogger(test_name)
    logger.setLevel(logging.DEBUG)
    
    # Console handler
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console.setFormatter(formatter)
    logger.addHandler(console)
    
    return logger


@pytest.fixture(scope="function")
def test_context(request, test_results_dir):
    """Provide test context information"""
    return {
        'test_name': request.node.name,
        'test_file': request.node.fspath,
        'results_dir': test_results_dir,
        'timestamp': pytest.timestamp
    }


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment (runs once per session)"""
    import time
    pytest.timestamp = time.strftime('%Y%m%d_%H%M%S')
    
    print("\n" + "="*60)
    print("HIL AUTOMATION TEST SUITE - AEB Testing")
    print("="*60)
    print(f"Test session started: {pytest.timestamp}")
    print("="*60 + "\n")
    
    yield
    
    print("\n" + "="*60)
    print("Test session completed")
    print("="*60 + "\n")


def pytest_collection_modifyitems(config, items):
    """Modify test collection"""
    # Add markers to tests based on their names
    for item in items:
        if "open_loop" in item.nodeid:
            item.add_marker(pytest.mark.openloop)
        if "closed_loop" in item.nodeid:
            item.add_marker(pytest.mark.closedloop)


def pytest_html_report_title(report):
    """Customize HTML report title"""
    report.title = "HIL Automation - AEB Test Report"
