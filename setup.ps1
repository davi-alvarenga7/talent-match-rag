# ==============================================================================
# setup.ps1 — Script de instalação e configuração do TalentMatch AI
# Execute com: powershell -ExecutionPolicy Bypass -File setup.ps1
# ==============================================================================

$ErrorActionPreference = "Stop"
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  TalentMatch AI — Setup de Ambiente" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan

# -----------------------------------------------------------------------------
# 1. Verificar se o Python está instalado
# -----------------------------------------------------------------------------
Write-Host "`n[1/6] Verificando instalação do Python..." -ForegroundColor Yellow
$pythonExe = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonExe) {
    Write-Host "Python não encontrado. Tentando instalar via winget..." -ForegroundColor Yellow
    winget install Python.Python.3.11 --accept-package-agreements --accept-source-agreements 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Falha ao instalar Python via winget. Instale manualmente em https://python.org e tente novamente."
    }
    refreshenv
    $pythonExe = Get-Command python -ErrorAction SilentlyContinue
}

if ($pythonExe) {
    Write-Host "Python encontrado: $($pythonExe.Source) — versão $($pythonExe.Version)" -ForegroundColor Green
} else {
    Write-Error "Python não está disponível. Abortando."
}

# -----------------------------------------------------------------------------
# 2. Criar ambiente virtual
# -----------------------------------------------------------------------------
Write-Host "`n[2/6] Criando ambiente virtual (.venv)..." -ForegroundColor Yellow
if (-not (Test-Path ".venv")) {
    & python -m venv .venv
    if ($LASTEXITCODE -ne 0) { Write-Error "Falha ao criar ambiente virtual." }
    Write-Host "Ambiente virtual criado com sucesso." -ForegroundColor Green
} else {
    Write-Host "Ambiente virtual já existe. Pulando." -ForegroundColor Green
}

# -----------------------------------------------------------------------------
# 3. Ativar venv e instalar dependências
# -----------------------------------------------------------------------------
Write-Host "`n[3/6] Instalando dependências (requirements.txt)..." -ForegroundColor Yellow
$activateScript = Join-Path -Path ".venv" -ChildPath "Scripts\Activate.ps1"
& $activateScript
pip install --upgrade pip 2>$null | Out-Null
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { Write-Error "Falha ao instalar dependências." }
Write-Host "Dependências instaladas." -ForegroundColor Green

# -----------------------------------------------------------------------------
# 4. Configurar credenciais (.env)
# -----------------------------------------------------------------------------
Write-Host "`n[4/6] Configurando credenciais (.env)..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Arquivo .env criado a partir do .env.example." -ForegroundColor Green
    Write-Host "IMPORTANTE: Edite o arquivo .env e preencha sua OPENROUTER_API_KEY." -ForegroundColor Cyan
} else {
    Write-Host "Arquivo .env já existe. Pulando." -ForegroundColor Green
}

# -----------------------------------------------------------------------------
# 5. Gerar currículos fictícios de teste
# -----------------------------------------------------------------------------
Write-Host "`n[5/6] Gerando currículos fictícios em data/curriculos/..." -ForegroundColor Yellow
& python scripts/generate_resumes.py
if ($LASTEXITCODE -ne 0) { Write-Error "Falha ao gerar currículos." }
Write-Host "Currículos gerados." -ForegroundColor Green

# -----------------------------------------------------------------------------
# 6. Rodar a aplicação Streamlit
# -----------------------------------------------------------------------------
Write-Host "`n[6/6] Iniciando o Streamlit..." -ForegroundColor Yellow
Write-Host "A aplicação será aberta em http://localhost:8501" -ForegroundColor Cyan
& streamlit run app.py
