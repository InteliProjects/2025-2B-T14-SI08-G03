#!/bin/bash
# Docker Quick Reference - Save as docker-commands.sh
# Run: bash docker-commands.sh [command]

PROJECT_ROOT="C:\Users\Isadora Gatto\2025-2B-T14-SI08-G03"
PROFILE="--profile test"

echo "🐳 Docker Commands for ETL Testing"
echo "===================================="
echo ""

case "$1" in
  build)
    echo "📦 Building Docker image..."
    cd "$PROJECT_ROOT"
    docker-compose build
    ;;
  
  test-simple)
    echo "🧪 Running tests (simple)..."
    cd "$PROJECT_ROOT"
    docker-compose run --rm $PROFILE etl-tests
    ;;
  
  test-verbose)
    echo "🧪 Running tests (verbose)..."
    cd "$PROJECT_ROOT"
    docker-compose run --rm $PROFILE etl-tests \
      poetry run pytest -v --cov=src/etl_utils --cov-report=term-missing tests/
    ;;
  
  test-etl-only)
    echo "🧪 Running ETL tests only..."
    cd "$PROJECT_ROOT"
    docker-compose run --rm $PROFILE etl-tests \
      poetry run pytest -v tests/test_etl_utils.py --cov=src/etl_utils
    ;;
  
  shell)
    echo "🔧 Opening container shell..."
    cd "$PROJECT_ROOT"
    docker-compose run --rm $PROFILE etl-tests bash
    ;;
  
  clean)
    echo "🗑️  Cleaning Docker artifacts..."
    docker-compose down -v
    docker rmi dataapp_etl-tests 2>/dev/null || true
    echo "✅ Clean complete"
    ;;
  
  coverage-report)
    echo "📊 Opening coverage report..."
    if [ -f "htmlcov/index.html" ]; then
      if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        xdg-open htmlcov/index.html
      elif [[ "$OSTYPE" == "darwin"* ]]; then
        open htmlcov/index.html
      elif [[ "$OSTYPE" == "msys" ]]; then
        start htmlcov/index.html
      fi
    else
      echo "❌ Coverage report not found. Run tests first."
    fi
    ;;
  
  logs)
    echo "📋 Viewing container logs..."
    cd "$PROJECT_ROOT"
    docker-compose logs -f etl-tests
    ;;
  
  ps)
    echo "📊 Listing running containers..."
    docker-compose ps
    ;;
  
  *)
    echo "Usage: bash docker-commands.sh [command]"
    echo ""
    echo "Available commands:"
    echo "  build          - Build Docker image"
    echo "  test-simple    - Run tests (simple output)"
    echo "  test-verbose   - Run tests (verbose output)"
    echo "  test-etl-only  - Run only ETL tests"
    echo "  shell          - Open container shell (for debugging)"
    echo "  clean          - Remove Docker containers and images"
    echo "  coverage-report- Open HTML coverage report in browser"
    echo "  logs           - View container logs"
    echo "  ps             - List running containers"
    echo ""
    echo "Example:"
    echo "  bash docker-commands.sh build"
    echo "  bash docker-commands.sh test-verbose"
    echo "  bash docker-commands.sh shell"
    ;;
esac
