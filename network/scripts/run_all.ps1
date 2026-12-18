# run_all.ps1 —— Windows 版一键跑通（对应 scripts/run_all.sh）
#
#   .\scripts\run_all.ps1                          # 默认 t5-protocol-rfc
#   .\scripts\run_all.ps1 -Topic t2-cve-attack     # 换选题
#   .\scripts\run_all.ps1 -Topic t2-cve-attack -Fixture   # 用离线示意语料
#
# 与 run_all.sh 的两处差异（都是 Windows 下的真实缺陷修复）：
#   1. 解释器路径用 .venv\Scripts\python.exe（bash 版写死 .venv/bin/python）；
#   2. 方法C 的 LLM 产物文件名做两种兼容（t5_agent_llm.json / t5-protocol-rfc_agent_llm.json），
#      否则 run_all.sh 会静默跳过方法C。

param(
    [string]$Topic = "t5-protocol-rfc",
    [switch]$Fixture
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    throw "找不到 $py`n请先建 venv 并安装依赖：`n  py -3.11 -m venv .venv`n  .\.venv\Scripts\python.exe -m pip install -r requirements.txt"
}

Set-Location $root
$env:PYTHONIOENCODING = 'utf-8'

function Step([string]$t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }

Step "0. 语料"
$corpusDir = "data/corpus/$Topic"
if ($Fixture) {
    & $py scripts/fetch_corpus.py --topic $Topic --fixture
}
elseif (-not (Test-Path $corpusDir) -or -not (Get-ChildItem $corpusDir -File -ErrorAction SilentlyContinue)) {
    & $py scripts/fetch_corpus.py --topic $Topic
}
else {
    Write-Host "$corpusDir 已有语料，跳过下载"
}

Step "1. 本体（阶段一）"
& $py -m kgc.ontology --topic $Topic
& $py -m kgc.ontology --topic $Topic --check

Step "2. 方法A 规则/词典"
& $py -m kgc.rule --topic $Topic

Step "3. 方法B 模型"
& $py -m kgc.model --topic $Topic --min-prob 0.5 --cv

Step "4. 方法C LLM（离线产物）"
$short = ($Topic -split '-')[0]
$candidates = @(
    "data/llm_output/${Topic}_agent_llm.json",
    "data/llm_output/${short}_agent_llm.json"
)
$llmFile = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($llmFile) {
    $rel = Resolve-Path $llmFile -Relative
    & $py -m kgc.llm --topic $Topic --from-file $rel
}
else {
    Write-Host "缺少 LLM 离线产物（试过：$($candidates -join ' / ')），跳过方法C；报告中说明即可" -ForegroundColor Yellow
}

Step "5. 融合（阶段二）"
& $py -m kgc.fuse --topic $Topic

Step "6. 建图"
& $py -m kgc.kg --topic $Topic

Step "7. 金标准自检 + 评测"
& $py scripts/check_gold.py --topic $Topic
if ($LASTEXITCODE -ne 0) { Write-Host "⚠ 金标准自检未通过：先修 gold.jsonl 再看评测结论" -ForegroundColor Yellow }
& $py -m kgc.evaluate --topic $Topic

Step "8. 阶段三：KG 增强问答"
& $py -m kgc.agent_app --topic $Topic bench

Write-Host "`n全部完成。产物：" -ForegroundColor Green
Write-Host "  本体   data/ontology/${Topic}_ontology.{ttl,json}"
Write-Host "  抽取   data/extraction/${Topic}_{rule,model,llm,ensemble}.json"
Write-Host "  图谱   data/kg/${Topic}_kg.{json,ttl,graphml}"
Write-Host "  报告   data/reports/${Topic}_{eval.json,eval.md,qa_bench.json}"
Write-Host "`nMCP 冒烟：.\.venv\Scripts\python.exe scripts\mcp_smoke_client.py --topic $Topic"
