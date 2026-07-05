@echo off
setlocal EnableExtensions

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "WORKSPACE_DIR=%%~fI"
set "WORKSPACE_CONFIG=%WORKSPACE_DIR%\.ticket-testing-helper.env"

if exist "%USERPROFILE%\.ticket-testing-helper.env" (
  for /f "usebackq tokens=1,* delims==" %%A in ("%USERPROFILE%\.ticket-testing-helper.env") do set "%%A=%%B"
)

if exist "%WORKSPACE_CONFIG%" (
  for /f "usebackq tokens=1,* delims==" %%A in ("%WORKSPACE_CONFIG%") do set "%%A=%%B"
)

if "%~1"=="" goto usage
if /I "%~1"=="-h" goto usage
if /I "%~1"=="--help" goto usage

set "DRY_RUN=0"
if /I "%~1"=="--dry-run" (
  set "DRY_RUN=1"
  shift
)
if /I "%~1"=="--no-update" (
  set "DRY_RUN=1"
  shift
)

set "TICKET_ID=%~1"
if "%TICKET_ID%"=="" goto usage
if not "%~2"=="" (
  echo Unexpected argument: %~2 1>&2
  exit /b 2
)

where codex >nul 2>nul
if errorlevel 1 (
  echo Codex CLI was not found. Install/open Codex, then try again. 1>&2
  exit /b 127
)

set "JIRA_BASE_URL_VALUE=%JIRA_BASE_URL%"
if "%JIRA_BASE_URL_VALUE%"=="" (
  echo Missing Jira site. Set JIRA_BASE_URL once in %WORKSPACE_CONFIG%. 1>&2
  exit /b 2
)

set "GITHUB_OWNER_VALUE=%GITHUB_OWNER%"
if "%GITHUB_OWNER_VALUE%"=="" set "GITHUB_OWNER_VALUE=not set; infer from linked PR URLs"

set "GITHUB_REPOS_VALUE=%GITHUB_REPOS%"
if "%GITHUB_REPOS_VALUE%"=="" set "GITHUB_REPOS_VALUE=not set; infer from linked PR URLs"

if "%DRY_RUN%"=="1" (
  set "WRITE_INSTRUCTION=Do not update Jira. Print the proposed Test Notes section only."
) else (
  set "WRITE_INSTRUCTION=Update Jira by adding or replacing a Test Notes section in the ticket description. Place it after QA risk notes and before Out of scope when those sections exist. Keep unrelated ticket content unchanged."
)

set "LOG_FILE=%TEMP%\ticket-testing-helper-%TICKET_ID%-%RANDOM%.log"
set "OUT_FILE=%TEMP%\ticket-testing-helper-%TICKET_ID%-%RANDOM%.out"

echo Preparing QA Test Notes for %TICKET_ID%...

(
  echo Read and follow %WORKSPACE_DIR%\ticket-testing-helper\SKILL.md.
  echo.
  echo Ticket id: %TICKET_ID%
  echo Jira site: %JIRA_BASE_URL_VALUE%
  echo GitHub owner allow-list: %GITHUB_OWNER_VALUE%
  echo GitHub repo allow-list: %GITHUB_REPOS_VALUE%
  echo.
  echo Task:
  echo - Analyze the Jira ticket and linked GitHub PRs.
  echo - Generate crisp but full-context QA notes: short, exact, actionable, and not vague.
  echo - Include changed areas, expected values, validation checks, regression areas, and test evidence when available.
  echo - Fast path: fetch the Jira ticket once, inspect description/comments/remote links for GitHub PR URLs, then fetch only those PRs.
  echo - If no PR URL is found, do at most one scoped GitHub PR lookup inside the configured owner/repo allow-list. Do not do broad GitHub searches.
  echo - Do not inspect PR comments, reviews, or review threads unless the ticket or PR body explicitly says QA notes are there.
  echo - Keep the terminal response short: ticket URL, PR URLs, and the Test Notes content.
  echo - %WRITE_INSTRUCTION%
  echo - In your final answer, include the ticket URL, linked PR URLs, and the exact Test Notes content generated.
) | codex --ask-for-approval never -c "model_reasoning_effort=""low""" exec -o "%OUT_FILE%" --skip-git-repo-check --sandbox workspace-write -C "%WORKSPACE_DIR%" - > "%LOG_FILE%" 2>&1

if errorlevel 1 (
  findstr /C:"turn interrupted" "%LOG_FILE%" >nul 2>nul
  if not errorlevel 1 (
    echo Stopped.
    if exist "%OUT_FILE%" del "%OUT_FILE%" >nul 2>nul
    if exist "%LOG_FILE%" del "%LOG_FILE%" >nul 2>nul
    exit /b 130
  )
  echo Could not finish %TICKET_ID%. Technical log: %LOG_FILE% 1>&2
  if exist "%OUT_FILE%" del "%OUT_FILE%" >nul 2>nul
  exit /b 1
)

type "%OUT_FILE%"
del "%OUT_FILE%" >nul 2>nul
del "%LOG_FILE%" >nul 2>nul
exit /b 0

:usage
echo Usage:
echo   ticket-testing-helper ^<JIRA_TICKET_ID^>
echo.
echo Example:
echo   ticket-testing-helper KAN-1
echo.
echo Behavior:
echo   Generates crisp QA Test Notes and updates the Jira ticket's Test Notes section.
exit /b 2
