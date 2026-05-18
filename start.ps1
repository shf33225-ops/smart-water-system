$env:Path = "C:\Program Files\nodejs;" + $env:Path
$env:Path = "D:\anaconda3;" + $env:Path

Write-Host "================================"
Write-Host "智慧水利应用系统 - 启动脚本"
Write-Host "================================"
Write-Host ""

# 检查环境
Write-Host "[1/2] 检查环境..."
$nodeVersion = & "node" --version 2>$null
$pythonVersion = & "python" --version 2>$null

if ($nodeVersion) { Write-Host "  Node.js: $nodeVersion" } else { Write-Host "  ERROR: Node.js not found"; exit 1 }
if ($pythonVersion) { Write-Host "  Python: $pythonVersion" } else { Write-Host "  ERROR: Python not found"; exit 1 }
Write-Host ""

# 启动后端
Write-Host "[2/2] 启动后端服务..."
$backendPath = Join-Path $PSScriptRoot "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; python main.py" -WindowStyle Normal
Write-Host "  后端服务启动中... (http://localhost:8000)"
Write-Host ""

# 等待后端启动
Start-Sleep -Seconds 3

# 启动前端
Write-Host "[3/3] 启动前端服务..."
$frontendPath = Join-Path $PSScriptRoot "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; node node_modules/vite/bin/vite.js --host 0.0.0.0 --port 3000" -WindowStyle Normal
Write-Host "  前端服务启动中... (http://localhost:3000)"
Write-Host ""

Write-Host "================================"
Write-Host "启动完成！"
Write-Host "后端API: http://localhost:8000"
Write-Host "前端界面: http://localhost:3000"
Write-Host "API文档: http://localhost:8000/docs"
Write-Host "================================"
