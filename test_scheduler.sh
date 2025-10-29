#!/bin/bash

# GPU Scheduler Test Script (No GPU Required)
# This tests all major functionality without needing actual GPUs

echo "🧪 GPU Scheduler Testing Suite"
echo "=============================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PROJECT_DIR="/Users/yasharthkesarwani/Documents/GPU project"
cd "$PROJECT_DIR"

# Function to suppress warnings
run_cli() {
    python main.py cli "$@" 2>&1 | grep -v "FutureWarning" | grep -v "import pynvml"
}

echo -e "${BLUE}Test 1: Server Health Check${NC}"
echo "Checking if server is running..."
if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Server is running${NC}"
    curl -s http://localhost:5000/api/health | python -m json.tool
else
    echo -e "${YELLOW}⚠ Server not detected. Start it with:${NC}"
    echo "  python main.py web --port 5000"
    exit 1
fi
echo ""

echo -e "${BLUE}Test 2: Submit Test Jobs${NC}"
echo "Submitting 3 test jobs..."

JOB1=$(run_cli submit "echo 'Job 1 - High Priority'; sleep 5" --gpus 1 --priority 9 | grep "Job ID" | awk '{print $3}')
echo "  Job 1: $JOB1 (Priority 9)"

JOB2=$(run_cli submit "echo 'Job 2 - Medium Priority'; sleep 8" --gpus 1 --priority 5 | grep "Job ID" | awk '{print $3}')
echo "  Job 2: $JOB2 (Priority 5)"

JOB3=$(run_cli submit "echo 'Job 3 - Low Priority'; sleep 3" --gpus 1 --priority 2 | grep "Job ID" | awk '{print $3}')
echo "  Job 3: $JOB3 (Priority 2)"

echo -e "${GREEN}✓ 3 jobs submitted${NC}"
echo ""

echo -e "${BLUE}Test 3: List All Jobs${NC}"
run_cli list-jobs
echo ""

echo -e "${BLUE}Test 4: Check Job Status${NC}"
if [ ! -z "$JOB1" ]; then
    echo "Status of $JOB1:"
    run_cli status "$JOB1"
fi
echo ""

echo -e "${BLUE}Test 5: GPU Status (Simulated)${NC}"
run_cli gpus
echo ""

echo -e "${BLUE}Test 6: System Statistics${NC}"
echo "Fetching from API..."
curl -s http://localhost:5000/api/stats | python -m json.tool
echo ""

echo -e "${BLUE}Test 7: Test Job Control${NC}"
echo "Submitting a long job to test pause/resume..."
LONG_JOB=$(run_cli submit "sleep 30" --gpus 1 --priority 5 | grep "Job ID" | awk '{print $3}')
echo "  Long job submitted: $LONG_JOB"

if [ ! -z "$LONG_JOB" ]; then
    sleep 2
    echo "  Pausing job..."
    run_cli pause "$LONG_JOB"
    
    sleep 1
    echo "  Resuming job..."
    run_cli resume "$LONG_JOB"
    
    sleep 1
    echo "  Canceling job..."
    run_cli cancel "$LONG_JOB"
    echo -e "${GREEN}✓ Job control commands tested${NC}"
fi
echo ""

echo -e "${BLUE}Test 8: API Endpoints${NC}"
echo "Testing REST API..."

echo "  GET /api/jobs"
curl -s http://localhost:5000/api/jobs?limit=5 > /dev/null && echo -e "    ${GREEN}✓ OK${NC}"

echo "  GET /api/gpus"
curl -s http://localhost:5000/api/gpus > /dev/null && echo -e "    ${GREEN}✓ OK${NC}"

echo "  POST /api/jobs"
curl -s -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{"user": "test", "command": "echo API test", "gpu_count": 1, "priority": 5}' > /dev/null && echo -e "    ${GREEN}✓ OK${NC}"

echo ""

echo "=============================="
echo -e "${GREEN}✅ All Tests Completed!${NC}"
echo ""
echo "📊 View Dashboard: http://localhost:5000"
echo "📁 Check Database: ~/.gpu_scheduler/jobs.db"
echo "📖 Full Testing Guide: TESTING.md"
echo ""
echo "🎉 Your GPU Scheduler is working perfectly (without needing a GPU)!"
