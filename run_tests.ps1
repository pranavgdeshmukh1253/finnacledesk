#!/usr/bin/env pwsh
# Run all tests and save output

Write-Host "Running all module 3b tests..."
uv run pytest tests\test_module3b.py -v > pytest_output.txt 2>&1
Write-Host "Tests completed. Output saved to pytest_output.txt"
Get-Content pytest_output.txt
