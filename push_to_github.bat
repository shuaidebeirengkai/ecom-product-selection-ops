@echo off
chcp 65001 >nul
REM ============================================================
REM  一键推送到 GitHub（Windows 批处理）
REM  用法：双击运行，按提示输入 GitHub 用户名和仓库名
REM  前提：已在 GitHub 注册账号并创建好一个空仓库（可带 README 也行）
REM ============================================================
echo.
echo  ============================================================
echo   推送「电商选品运营技能」到 GitHub
echo  ============================================================
echo.

set /p GH_USER=请输入你的 GitHub 用户名:
set /p GH_REPO=请输入目标仓库名（默认 ecom-product-selection-ops）:
if "%GH_REPO%"=="" set GH_REPO=ecom-product-selection-ops

echo.
echo  即将推送到: https://github.com/%GH_USER%/%GH_REPO%
echo  如果尚未创建该仓库，请先到 https://github.com/new 创建（可选勾选 Add a README）
echo.
pause

REM 方式一：HTTPS + Personal Access Token（推荐，无需配置 SSH）
REM  生成 token：GitHub 头像 - Settings - Developer settings - Personal access tokens - Tokens (classic)
REM  勾选 repo 权限；推送时用户名填 GitHub 用户名，密码填 token（不是账号密码）
echo.
echo  --- 推送（HTTPS）---
git remote remove origin 2>nul
git remote add origin https://github.com/%GH_USER%/%GH_REPO%.git
git branch -M main
git push -u origin main

if %errorlevel%==0 (
  echo.
  echo  ✅ 推送成功！仓库地址：https://github.com/%GH_USER%/%GH_REPO%
) else (
  echo.
  echo  ❌ 推送失败。常见原因：
  echo     1. 仓库不存在 —— 先到 https://github.com/new 创建
  echo     2. 认证失败 —— HTTPS 需要用 Personal Access Token 当密码
  echo     3. 网络问题 —— 挂代理后重试，或改用 SSH 方式（见 README）
)
echo.
pause
