@echo off
echo Cleaning up Customer 360 Kind cluster...

echo 1. Deleting cluster...
kind delete cluster --name customer360

echo 2. Cleanup complete!
pause