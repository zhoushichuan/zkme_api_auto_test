#Requires -Version 5.0
<#
.SYNOPSIS
    Android Monkey 完整测试工具 - 支持所有关键指标
    
.DESCRIPTION
    支持检测：
    - 指标：Crash、ANR、OOM
    
.NOTES
    版本: 2.2 Complete Edition (Fix2 - Flutter 适配 + 稳健性修复)
    日期: 2026-02-24
    修复:
      - Fix2-1: 移除 continue 导致主循环无法自然退出的 Bug
      - Fix2-2: 新增 Dart 层 Unhandled Exception / Flutter Engine Fatal 崩溃检测
      - Fix2-3: Native Crash 上下文匹配增加 Flutter 线程特征（FlutterUI/RasterWorker 等）
      - Fix2-4: Monkey 启动去掉 cmd.exe 中间层，直接调用 adb，消除多层转义风险
      - Fix2-5: 种子默认随机生成（-1），每次覆盖不同路径；指定正整数可复现
      - Fix2-6: Native Heap OOM 检测（alloc failed / mmap failed / Skia Error / LMK 被杀）
      - Fix2-7: Bugreport Job 改为唯一名称 + 自动清理已完成 Job，消除名称冲突
#>

# ============================================================================
# 初始化设置
# ============================================================================

$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ProgressPreference = "SilentlyContinue"

# 【新增】预启动 ADB daemon，避免首次调用时的启动消息触发错误
try {
    $null = & adb start-server 2>&1
    Start-Sleep -Seconds 1
}
catch {}

# 在 ADB 预热后再设置严格错误处理
$ErrorActionPreference = "Stop"

trap {
    Write-Host ""; Write-Host "[致命错误] $_" -ForegroundColor Red
    try { Stop-MonkeyProc } catch {}
    try { Get-Job | Stop-Job -ErrorAction SilentlyContinue; Start-Sleep 1; Get-Job | Remove-Job -Force -ErrorAction SilentlyContinue } catch {}
    try { & adb shell svc power stayon false 2>&1 | Out-Null } catch {}
    Write-Host ""; Write-Host "按任意键退出..." -ForegroundColor Gray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

# ============================================================================
# 配置区
# ============================================================================

$Config = @{
    LogDir           = Join-Path $PSScriptRoot "adb_log"
    PackageName      = "com.zkme.app"
    MainActivity     = ".MainActivity"
    EventCount       = 30000
    Throttle         = 500
    # -1 = 每次随机生成种子（覆盖更多路径）；指定正整数 = 固定种子（用于复现问题）
    Seed             = -1
    GuardianInterval = 3
    # 【新增】内存采样间隔（秒）。跑 4h 建议 300(5分钟) 或 600(10分钟)
    MeminfoIntervalSec = 300
    # 【新增】bugreport 触发冷却时间（秒）。避免同一类异常刷屏导致反复生成巨大的 bugreport
    BugreportCooldownSec = 900
    # 【新增】bugreport 最大生成数量（避免磁盘占满）。达到上限后仍继续记录信号/日志，但不再生成新的 bugreport
    MaxBugreports = 5
    # AppSwitch=3%: 模拟用户前后台切换，测试 Flutter 生命周期（inactive/paused/resumed）
    Events           = @{ Touch = 57; Motion = 25; Trackball = 0; Nav = 15; MajorNav = 0; SysKeys = 0; AppSwitch = 3; AnyEvent = 0 }
}

# ============================================================================
# 全局变量
# ============================================================================

$Global:TestData = @{ Timestamp = ""; AppPID = ""; UserStopped = $false; LogFiles = @{}; Jobs = @{}; StartTime = Get-Date }

# ============================================================================
# 辅助函数
# ============================================================================

function Write-Step { 
    param([string]$m, [ValidateSet('Info', 'Success', 'Warning', 'Error')][string]$t = 'Info')
    $c = @{Info = 'Yellow'; Success = 'Green'; Warning = 'DarkYellow'; Error = 'Red' }
    $p = switch ($t) { Success { '✓' }Warning { '⚠' }Error { '✗' }default { '►' } }
    Write-Host "$p $m" -ForegroundColor $c[$t]
}

function Write-Sub { 
    param([string]$m, [string]$color = 'Gray')
    Write-Host "       $m" -ForegroundColor $color
}

function Stop-AllJobs {
    Write-Step "正在停止所有后台任务..." "Info"
    $jobs = @(Get-Job -ErrorAction SilentlyContinue)
    if ($jobs.Count -eq 0) { Write-Sub "没有需要停止的后台任务"; return }
    foreach ($j in $jobs) { 
        if ($j.State -eq 'Running') { 
            try { $j | Stop-Job -ErrorAction Stop }
            catch { Write-Sub "[警告] 停止失败: $($j.Id)" 'Yellow' } 
        } 
    }
    Start-Sleep 1
    foreach ($j in @(Get-Job -ErrorAction SilentlyContinue)) { 
        try { $j | Remove-Job -Force -ErrorAction Stop }catch {} 
    }
    if (@(Get-Job -ErrorAction SilentlyContinue).Count -eq 0) { 
        Write-Sub "[成功] 所有后台任务已停止" 'Green' 
    }
}

function Test-Adb { 
    try { $null = & adb version 2>&1; $true }
    catch { $false } 
}

function Ensure-Dir { 
    param([string]$p) 
    if (-not(Test-Path $p)) { 
        New-Item -ItemType Directory -Path $p -Force | Out-Null
        Write-Sub "已创建目录: $p" 
    }
    else { 
        Write-Sub "目录已存在: $p" 
    } 
}

function Build-LaunchComponent {
    param([string]$pkg, [string]$activity)
    if ([string]::IsNullOrWhiteSpace($activity)) { return $null }
    if ($activity.StartsWith('.')) { return "$pkg/$activity" }
    if ($activity.StartsWith($pkg)) { return "$pkg/$activity" }
    return "$pkg/.$activity"
}

function Resolve-LauncherActivity {
    param([string]$pkg)
    $out = & adb shell cmd package resolve-activity --brief $pkg 2>&1
    $line = ($out | Select-Object -First 1).Trim()
    if ($line -match "^$([regex]::Escape($pkg))\/\S+") { return $line }
    $dump = & adb shell dumpsys package $pkg 2>&1
    $m = ($dump -split "`n") | Where-Object { $_ -match 'LAUNCHER' -or $_ -match 'MAIN' } | Select-Object -First 1
    if ($m -and $m -match "(\S+\/\S+)") { return $matches[1] }
    return $null
}

function Get-AppPID { 
    param([string]$pkg)
    $appPid = (& adb shell pidof $pkg 2>&1).Trim()
    if ($appPid -match '^\d+$') { $appPid } else { $null }
}

# ===========================
# 【修法1新增】设备在线/monkey PID 探测
# ===========================

function Test-DeviceOnline {
    try {
        $d = & adb devices 2>&1
        $online = @($d | Select-String "device$" | Where-Object { $_ -notmatch "List of devices" }).Count -eq 1
        return $online
    }
    catch { 
        return $false 
    }
}

function Get-MonkeyPidSafe {
    try {
        $p = (& adb shell "pidof com.android.commands.monkey" 2>$null).Trim()
        if ($p -match '^\d+$') { return $p }
    }
    catch {}
    return $null
}

function Stop-MonkeyProc {
    Write-Sub "尝试终止设备上的 Monkey..."

    # 【修法1增强】断连时无法 kill，直接提示并返回，避免误以为已终止
    if (-not (Test-DeviceOnline)) {
        Write-Sub "⚠ 当前 ADB 无设备连接，无法终止 Monkey（请先恢复连接）" 'Yellow'
        return
    }
    
    # 方法1：使用 pidof（推荐，最直接）
    $monkeyPidRaw = & adb shell "pidof com.android.commands.monkey" 2>$null
    $monkeyPid = if ($monkeyPidRaw) { $monkeyPidRaw.Trim() } else { $null }
    if ($monkeyPid -and $monkeyPid -match '^\d+$') {
        Write-Sub "发现 Monkey 进程 PID: $monkeyPid" 'Gray'
        Write-Sub "正在终止进程 $monkeyPid ..." 'Gray'
        & adb shell "kill -9 $monkeyPid" 2>$null | Out-Null
        Start-Sleep -Seconds 1
    }
    
    # 方法2：查找所有包含 monkey 的进程（兼容备用）
    $psOutput = & adb shell "ps | grep monkey" 2>$null
    
    if (-not $psOutput -and -not $monkeyPid) {
        Write-Sub "✓ 未发现 Monkey 进程" 'Green'
        return
    }
    
    # 解析进程号（兼容不同 ps 输出格式）
    $pids = @()
    foreach ($line in $psOutput) {
        if ($line -match 'monkey') {
            $parts = $line -split '\s+' | Where-Object { $_ -ne '' }
            for ($i = 0; $i -lt [Math]::Min(3, $parts.Count); $i++) {
                if ($parts[$i] -match '^\d+$') {
                    $testPid = $parts[$i]
                    if ($testPid -ne $monkeyPid -and $testPid -gt 100) {
                        $pids += $testPid
                        break
                    }
                }
            }
        }
    }
    
    # 去重并终止所有找到的 Monkey 进程
    $pids = $pids | Select-Object -Unique
    if ($pids.Count -gt 0) {
        foreach ($targetMonkeyPid in $pids) {
            Write-Sub "发现额外 Monkey 进程 PID: $targetMonkeyPid，正在终止..." 'Gray'
            & adb shell "kill -9 $targetMonkeyPid" 2>$null | Out-Null
        }
        Start-Sleep -Seconds 1
    }
    
    # 最终验证（使用 pkill 作为兜底）
    & adb shell "pkill -9 monkey" 2>$null | Out-Null
    Start-Sleep -Seconds 1
    
    # 验证是否终止成功
    $checkPs = & adb shell "ps | grep monkey" 2>$null
    $checkPidofRaw = & adb shell "pidof com.android.commands.monkey" 2>$null
    $checkPidof = if ($checkPidofRaw) { $checkPidofRaw.Trim() } else { $null }
    
    if (-not $checkPs -and -not $checkPidof) {
        Write-Sub "✓ Monkey 已成功终止" 'Green'
    }
    else {
        Write-Sub "⚠ Monkey 进程可能未完全终止，请手动检查" 'Yellow'
        if ($checkPidof) { Write-Sub "  残留 PID: $checkPidof" 'Yellow' }
    }
}

# Crash/异常去重辅助：按时间窗 + 归一化签名合并重复日志
function Get-LogTimeBucket {
    param(
        [string]$Line,
        [int]$WindowSeconds = 5
    )

    if ($Line -match '^(?<md>\d{2}-\d{2})\s+(?<hh>\d{2}):(?<mm>\d{2}):(?<ss>\d{2})\.\d{3}') {
        $safeWindow = [Math]::Max(1, $WindowSeconds)
        $bucket = [Math]::Floor(([int]$matches['ss']) / $safeWindow)
        return "{0} {1}:{2}:{3}" -f $matches['md'], $matches['hh'], $matches['mm'], $bucket
    }
    return "no-ts"
}

function Get-NormalizedLogSignature {
    param([string]$Line)

    if ([string]::IsNullOrWhiteSpace($Line)) { return "" }

    $sig = $Line.Trim()
    $sig = $sig -replace '^\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d{3}\s+', ''
    $sig = $sig -replace '\(\s*\d+\)', '(pid)'
    $sig = $sig -replace '\b(pid|tid)\s*[:=]?\s*\d+\b', '$1=<n>'
    $sig = $sig -replace '\b0x[0-9a-fA-F]+\b', '0x*'
    $sig = $sig -replace '\s+', ' '
    return $sig.Trim()
}

function Add-UniqueEvent {
    param(
        [hashtable]$Seen,
        [string]$Bucket,
        [string]$Signature
    )

    if ([string]::IsNullOrWhiteSpace($Signature)) { return $false }

    $key = "$Bucket|$Signature"
    if ($Seen.ContainsKey($key)) { return $false }

    $Seen[$key] = $true
    return $true
}

function Test-AppNativeCrashContext {
    param(
        [string[]]$ContextLines,
        [string]$PackageName,
        [string]$AppPid
    )

    if ($null -eq $ContextLines -or $ContextLines.Count -eq 0) { return $false }

    $pkgEsc = [regex]::Escape($PackageName)
    $patterns = @(
        "(?i)Process:\s+$pkgEsc",
        "(?i)cmdline:\s*$pkgEsc",
        "(?i)>>>\s*$pkgEsc\s*<<<",
        "(?i)\b$pkgEsc\/"
    )

    if ($AppPid -and $AppPid -match '^\d+$') {
        $pidEsc = [regex]::Escape($AppPid)
        $patterns += "(?i)\bpid\s*[:=]\s*$pidEsc\b"
        $patterns += "(?i)\btid\s*[:=]\s*$pidEsc\b"
    }

    foreach ($line in $ContextLines) {
        foreach ($pattern in $patterns) {
            if ($line -match $pattern) { return $true }
        }
    }

    return $false
}

# 分析 Logcat 日志（Crash/ANR/OOM + 被杀）
function Measure-LogcatIssues {
    param(
        [string]$LogFile,
        [string]$PackageName,
        [string]$AppPid = ""
    )
    
    $result = @{
        OOM = 0
        NativeOOM = 0
        ANR = 0
        JavaCrash = 0
        NativeCrash = 0
        FlutterCrash = 0
        Killed = 0
    }
    
    if (-not (Test-Path $LogFile)) { return $result }
    
    $content = Get-Content $LogFile -ErrorAction SilentlyContinue
    if ($content.Count -eq 0) { return $result }
    
    $pkgEsc = [regex]::Escape($PackageName)
    
    # OOM 检测（OutOfMemoryError，且上下文包含目标包名）
    $result.OOM = ($content | Select-String -Pattern "OutOfMemoryError" | Where-Object { $_.Line -match $pkgEsc } | Measure-Object).Count

    # ANR 检测（明确包含目标包名的 ANR）
    $result.ANR = ($content | Select-String -Pattern "ANR in\s+$pkgEsc|NOT RESPONDING.*$pkgEsc" | Measure-Object).Count

    # Java 崩溃：统计 FATAL EXCEPTION 块（通过上下文匹配包名）
    # 策略：找到 FATAL EXCEPTION 行后，往后看 10 行内是否出现 "Process: 包名"
    $javaCount = 0
    $javaSeen = @{}
    for ($i = 0; $i -lt $content.Count; $i++) {
        if ($content[$i] -match "FATAL EXCEPTION") {
            # 往后看 10 行
            $found = $false
            for ($j = $i; $j -lt [Math]::Min($i + 10, $content.Count); $j++) {
                if ($content[$j] -match "Process:\s+$pkgEsc") {
                    $found = $true
                    break
                }
            }
            if ($found) {
                $bucket = Get-LogTimeBucket -Line $content[$i] -WindowSeconds 5
                $signature = Get-NormalizedLogSignature -Line $content[$i]
                if (Add-UniqueEvent -Seen $javaSeen -Bucket $bucket -Signature $signature) {
                    $javaCount++
                }
            }
        }
    }
    $result.JavaCrash = $javaCount

    # Native 崩溃：只接受明确 Fatal signal，且上下文能归属到目标 app
    $nativeCount = 0
    $nativeSeen = @{}
    for ($i = 0; $i -lt $content.Count; $i++) {
        if ($content[$i] -match "(?i)Fatal signal") {
            $start = [Math]::Max(0, $i - 5)
            $end = [Math]::Min($i + 5, $content.Count - 1)
            $contextLines = @()
            for ($j = $start; $j -le $end; $j++) {
                $contextLines += $content[$j]
            }
            if (Test-AppNativeCrashContext -ContextLines $contextLines -PackageName $PackageName -AppPid $AppPid) {
                $bucket = Get-LogTimeBucket -Line $content[$i] -WindowSeconds 5
                $signature = Get-NormalizedLogSignature -Line $content[$i]
                if (Add-UniqueEvent -Seen $nativeSeen -Bucket $bucket -Signature $signature) {
                    $nativeCount++
                }
            }
        }
    }
    $result.NativeCrash = $nativeCount

    # Flutter/Dart 层崩溃：按时间窗 + 异常签名去重
    $flutterCount = 0
    $flutterSeen = @{}
    for ($i = 0; $i -lt $content.Count; $i++) {
        if ($content[$i] -match "(?i)E/flutter.*Unhandled Exception") {
            $bucket = Get-LogTimeBucket -Line $content[$i] -WindowSeconds 5
            $signature = Get-NormalizedLogSignature -Line $content[$i]
            if (Add-UniqueEvent -Seen $flutterSeen -Bucket $bucket -Signature $signature) {
                $flutterCount++
            }
        }
        elseif ($content[$i] -match "(?i)F/flutter") {
            $bucket = Get-LogTimeBucket -Line $content[$i] -WindowSeconds 5
            $signature = Get-NormalizedLogSignature -Line $content[$i]
            if (Add-UniqueEvent -Seen $flutterSeen -Bucket $bucket -Signature $signature) {
                $flutterCount++
            }
        }
        elseif ($content[$i] -match "(?i)ERROR:flutter/runtime/dart_vm_initializer") {
            $bucket = Get-LogTimeBucket -Line $content[$i] -WindowSeconds 5
            $signature = Get-NormalizedLogSignature -Line $content[$i]
            if (Add-UniqueEvent -Seen $flutterSeen -Bucket $bucket -Signature $signature) {
                $flutterCount++
            }
        }
    }
    $result.FlutterCrash = $flutterCount

    # 被系统杀（低内存/LMK 等）
    $result.Killed = ($content | Select-String -Pattern "lowmemorykiller.*$pkgEsc|lmkd.*kill.*$pkgEsc|Killing\s+\d+\s*:.*$pkgEsc|has died.*$pkgEsc|am_kill.*$pkgEsc" | Measure-Object).Count

    # Native 内存耗尽（Flutter 应用主要发生在 Skia/Impeller 的 Native Heap）
    $flutterCtx = "FlutterUI|RasterWorker|1\.ui|1\.raster|io\.flutter|DartWorker|libflutter\.so"
    $nativeOomCount = 0
    for ($i = 0; $i -lt $content.Count; $i++) {
        if ($content[$i] -match "(?i)(Out of memory|alloc failed|mmap failed|Skia Error.*allocat)") {
            $start = [Math]::Max(0, $i - 5)
            $end = [Math]::Min($i + 5, $content.Count - 1)
            for ($j = $start; $j -le $end; $j++) {
                if ($content[$j] -match $pkgEsc -or $content[$j] -match $flutterCtx) {
                    $nativeOomCount++
                    break
                }
            }
        }
    }
    $result.NativeOOM = $nativeOomCount
    
    return $result
}

# 【新增】写信号文件（跨 Job 通信用）
function Write-SignalLine {
    param(
        [string]$Path,
        [string]$Line
    )
    try {
        $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        "[$ts] $Line" | Out-File -FilePath $Path -Append -Encoding UTF8
    }
    catch {}
}

# 启动 bugreport 的后台任务（避免阻塞主流程）
function Start-BugreportCapture {
    param(
        [string]$OutZipPath
    )

    # 清理已完成/失败的 bugreport Job，释放名称和资源
    try {
        Get-Job -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like "BugreportCapture_*" -and $_.State -ne 'Running' } |
            Remove-Job -Force -ErrorAction SilentlyContinue
    } catch {}

    # 检查是否有 bugreport 正在运行（同一时间只允许一个，避免 adb 争抢）
    try {
        $running = Get-Job -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like "BugreportCapture_*" -and $_.State -eq 'Running' }
        if ($running) { return $false }
    } catch {}

    # 用时间戳生成唯一 Job 名称
    $jobName = "BugreportCapture_$(Get-Date -Format 'HHmmss_fff')"
    try {
        Start-Job -Name $jobName -ScriptBlock {
            param($ZipPath)
            try {
                & adb bugreport "$ZipPath" 2>&1 | Out-Null
            } catch {}
        } -ArgumentList $OutZipPath | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# 【新增】拉取 tombstones（你设备已验证可 pull）
function Pull-Tombstones {
    param(
        [string]$LocalDir
    )
    try {
        if (-not (Test-Path $LocalDir)) { New-Item -ItemType Directory -Path $LocalDir -Force | Out-Null }
        & adb pull "/data/tombstones" "$LocalDir" 2>&1 | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# 检测设备 Monkey 是否支持白名单参数
function Test-MonkeyWhitelistSupport {
    try {
        $help = & adb shell monkey -h 2>&1
        return ($help -match '--pkg-whitelist-file')
    }
    catch { 
        return $false 
    }
}

# 准备并推送 Monkey 白名单文件（仅包含目标包名）
function Prepare-MonkeyWhitelist {
    param([string]$pkg)
    $local = Join-Path $env:TEMP "monkey_pkg_whitelist.txt"
    try {
        Set-Content -Path $local -Value $pkg -Encoding ascii
        & adb push "$local" "/sdcard/monkey_pkg_whitelist.txt" 2>&1 | Out-Null
        return "/sdcard/monkey_pkg_whitelist.txt"
    }
    catch {
        return $null
    }
    finally {
        try { Remove-Item $local -Force -ErrorAction SilentlyContinue } catch {}
    }
}

# 评级函数
function Get-TestRating {
    param(
        [int]$Crash,
        [int]$ANR,
        [int]$OOM
    )
    
    $ratings = @{
        Crash = if ($Crash -eq 0) { "✓ 正常" }else { "⚠️ 高危" }
        ANR   = if ($ANR -eq 0) { "✓ 正常" }else { "⚠️ 高危" }
        OOM   = if ($OOM -eq 0) { "✓ 正常" }else { "⚠️ 高危" }
    }
    
    return $ratings
}

# ============================================================================
# 主程序
# ============================================================================

Clear-Host
Write-Host ("=" * 64) -ForegroundColor Cyan
Write-Host " Android Monkey 完整测试工具 v2.2 (Fix2)" -ForegroundColor Cyan
Write-Host " 支持 Crash/ANR/OOM + Flutter/Dart 崩溃检测" -ForegroundColor Cyan
Write-Host ("=" * 64) -ForegroundColor Cyan
Write-Host ""

try {
    Write-Step "[0/11] 清理可能残留的旧监控进程..." "Info"
    Stop-AllJobs
    Write-Host ""
    
    $Global:TestData.Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
    Write-Step "[1/11] 时间戳: $($Global:TestData.Timestamp)" "Info"
    Write-Host ""
    
    Write-Step "[2/11] 准备日志目录..." "Info"
    Ensure-Dir $Config.LogDir
    $Global:TestData.LogFiles = @{
        DeviceInfo = Join-Path $Config.LogDir "device_info_$($Global:TestData.Timestamp).txt"
        Logcat     = Join-Path $Config.LogDir "logcat_$($Global:TestData.Timestamp).log"
        Monkey     = Join-Path $Config.LogDir "monkey_$($Global:TestData.Timestamp).log"
        Guardian   = Join-Path $Config.LogDir "guardian_actions_$($Global:TestData.Timestamp).log"
        Meminfo    = Join-Path $Config.LogDir "meminfo_$($Global:TestData.Timestamp).log"
        Report     = Join-Path $Config.LogDir "report_$($Global:TestData.Timestamp).txt"
        # 【新增】跨 Job 通信的信号文件（检测到 ANR 时触发 bugreport）
        AnrSignal  = Join-Path $Config.LogDir "signal_anr_$($Global:TestData.Timestamp).log"
        # 【新增】Crash/OOM 信号文件（用于触发留证，不会停止 monkey）
        CrashSignal = Join-Path $Config.LogDir "signal_crash_$($Global:TestData.Timestamp).log"
        OomSignal   = Join-Path $Config.LogDir "signal_oom_$($Global:TestData.Timestamp).log"
        # 【新增】本次抓取目录
        BugreportDir   = Join-Path $Config.LogDir "bugreports_$($Global:TestData.Timestamp)"
        TombstonesDir  = Join-Path $Config.LogDir "tombstones_$($Global:TestData.Timestamp)"
    }
    Ensure-Dir $Global:TestData.LogFiles.BugreportDir
    Ensure-Dir $Global:TestData.LogFiles.TombstonesDir
    Write-Host ""
    
    Write-Step "[3/11] 检查环境与设备连接..." "Info"
    if (-not(Test-Adb)) { throw "ADB 命令无法执行！" }
    Write-Sub "✓ ADB 环境正常"
    $dev = & adb devices 2>&1 | Select-String "device$" | Where-Object { $_ -notmatch "List of devices" }
    if (($dev | Measure-Object).Count -eq 0) { throw "未检测到设备连接！" }
    if (($dev | Measure-Object).Count -gt 1) { throw "检测到多台设备！" }
    Write-Sub "✓ 设备已连接"
    Write-Host ""
    
    Write-Step "[4/11] 检查应用是否安装" "Info"
    $preResolvedComponent = Resolve-LauncherActivity -pkg $Config.PackageName
    if ($preResolvedComponent) {
        Write-Sub "✓ 通过 resolve-activity 确认可启动: $preResolvedComponent"
    }
    else {
        $pkgs0 = & adb shell pm list packages --user 0 2>&1
        if ($pkgs0 -match [regex]::Escape($Config.PackageName)) {
            Write-Sub "✓ 通过 pm list 确认已安装"
        }
        else {
            Write-Sub "[警告] 未找到该包" 'Yellow'
        }
    }
    Write-Host ""
    
    Write-Step "[5/11] 设备与应用初始化..." "Info"
    & adb shell svc power stayon true 2>&1 | Out-Null
    Write-Sub "✓ 已设置屏幕保持常亮"
    $component = if ($preResolvedComponent) { 
        $preResolvedComponent 
    }
    else { 
        Build-LaunchComponent -pkg $Config.PackageName -activity $Config.MainActivity 
    }
    if (-not $component) { $component = Resolve-LauncherActivity -pkg $Config.PackageName }
    if (-not $component) { throw "无法解析应用启动组件" }
    Write-Sub "启动组件: $component"
    # 记录真实可启动组件，供前台守护使用（避免 MainActivity 配错导致拉不回前台）
    $Global:TestData.LaunchComponent = $component
    & adb shell am start -W -n $component 2>&1 | Out-Null
    Start-Sleep -Seconds 3
    Write-Sub "✓ 已将应用置于前台"
    Write-Host ""
    
    Write-Step "[6/11] 收集设备信息..." "Info"
    $deviceModel = (& adb shell getprop ro.product.model).Trim()
    $androidVersion = (& adb shell getprop ro.build.version.release).Trim()
    $appVersion = (& adb shell dumpsys package $Config.PackageName | Select-String "versionName").ToString().Trim()
    @"
========== 测试环境信息 ==========
测试时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
测试包名: $($Config.PackageName)
事件数量: $($Config.EventCount)

----- 设备信息 -----
型号: $deviceModel
系统版本: Android $androidVersion

----- 应用信息 -----
$appVersion

----- Monkey 事件分配 -----
触摸: $($Config.Events.Touch)% | 滑动: $($Config.Events.Motion)% | 导航: $($Config.Events.Nav)%
"@ | Out-File -FilePath $Global:TestData.LogFiles.DeviceInfo -Encoding UTF8
    Write-Sub "✓ 设备信息已保存"
    Write-Host ""
    
    Write-Step "[7/11] 获取应用 PID..." "Info"
    $Global:TestData.AppPID = Get-AppPID -pkg $Config.PackageName
    if (-not $Global:TestData.AppPID) { throw "未能获取应用 PID！" }
    Write-Sub "应用 PID: $($Global:TestData.AppPID)"
    Write-Host ""
    
    Write-Step "[8/11] 启动后台监控..." "Info"
    & adb logcat -c 2>&1 | Out-Null
    
    # Logcat 监控
    $Global:TestData.Jobs.Logcat = Start-Job -Name "LogcatMonitor" -ScriptBlock {
        param($PackageName, $LogFile, $AnrSignalFile, $CrashSignalFile, $OomSignalFile)
        try { 
            # 不依赖 grep：按行过滤写入，保留 Flutter/Native 关键线索
            $pkgEsc = [regex]::Escape($PackageName)
            $filter = "(?i)($pkgEsc|AndroidRuntime|FATAL EXCEPTION|CRASH|ANR in|NOT RESPONDING|OutOfMemoryError|lowmemorykiller|lmkd|ActivityManager|tombstone|Fatal signal|libflutter|FlutterJNI|Dart VM|DartVM|SIGSEGV|SIGABRT|E/flutter|F/flutter|Unhandled Exception|ERROR:flutter/runtime|PlatformDispatcher|am_kill|onTrimMemory|Out of memory|alloc failed|mmap failed|Skia Error)"
            & adb logcat -v time 2>&1 | ForEach-Object {
                $line = $_
                if ($null -eq $line) { return }
                if ($line -match $filter) {
                    $line | Out-File -FilePath $LogFile -Append -Encoding UTF8
                }
                # ANR 触发信号：只要命中目标包名就写入信号文件（主线程会拉 bugreport）
                if ($line -match "(?i)(ANR in\\s+$pkgEsc|NOT RESPONDING.*$pkgEsc)") {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] $line" | Out-File -FilePath $AnrSignalFile -Append -Encoding UTF8
                }
                # Crash 触发信号：原生 Android 崩溃
                if ($line -match "(?i)(FATAL EXCEPTION|Fatal signal)") {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] $line" | Out-File -FilePath $CrashSignalFile -Append -Encoding UTF8
                }
                # Process 行包含包名时也写入（用于后续定位）
                if ($line -match "(?i)Process:\s+$pkgEsc") {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] $line" | Out-File -FilePath $CrashSignalFile -Append -Encoding UTF8
                }
                # Flutter/Dart 层崩溃信号：Dart Unhandled Exception、Flutter Engine Fatal
                if ($line -match "(?i)(E/flutter.*Unhandled Exception|F/flutter|ERROR:flutter/runtime/dart_vm_initializer)") {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] [FLUTTER] $line" | Out-File -FilePath $CrashSignalFile -Append -Encoding UTF8
                }
                # OOM 触发信号：Java heap + Native heap + LMK 杀进程
                if ($line -match "(?i)OutOfMemoryError") {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] [JAVA_OOM] $line" | Out-File -FilePath $OomSignalFile -Append -Encoding UTF8
                }
                if ($line -match "(?i)(lowmemorykiller|lmkd.*kill|Killing\\s+\\d+\\s*:)" -and $line -match $pkgEsc) {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] [LMK] $line" | Out-File -FilePath $OomSignalFile -Append -Encoding UTF8
                }
                if ($line -match "(?i)(am_kill|has died)" -and $line -match $pkgEsc) {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] [KILLED] $line" | Out-File -FilePath $OomSignalFile -Append -Encoding UTF8
                }
                # Native 内存分配失败（Flutter Skia/Impeller 渲染引擎常见）
                if ($line -match "(?i)(Out of memory|alloc failed|mmap failed|Skia Error.*allocat)" -and ($line -match $pkgEsc -or $line -match "FlutterUI|RasterWorker|libflutter|1\.ui|1\.raster")) {
                    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                    "[$ts] [NATIVE_OOM] $line" | Out-File -FilePath $OomSignalFile -Append -Encoding UTF8
                }
            }
        }
        catch {}
    } -ArgumentList $Config.PackageName, $Global:TestData.LogFiles.Logcat, $Global:TestData.LogFiles.AnrSignal, $Global:TestData.LogFiles.CrashSignal, $Global:TestData.LogFiles.OomSignal
    Write-Sub "✓ Logcat 监控已启动"

    # Meminfo 采样（用于 OOM/被杀归因）
    $Global:TestData.Jobs.Meminfo = Start-Job -Name "MeminfoSampler" -ScriptBlock {
        param($PackageName, $LogFile, $IntervalSec)
        try {
            while ($true) {
                $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
                "===== [$ts] dumpsys meminfo $PackageName =====" | Out-File -FilePath $LogFile -Append -Encoding UTF8
                & adb shell dumpsys meminfo $PackageName 2>&1 | Out-File -FilePath $LogFile -Append -Encoding UTF8
                "`r`n" | Out-File -FilePath $LogFile -Append -Encoding UTF8
                Start-Sleep -Seconds $IntervalSec
            }
        } catch {}
    } -ArgumentList $Config.PackageName, $Global:TestData.LogFiles.Meminfo, $Config.MeminfoIntervalSec
    Write-Sub "✓ Meminfo 采样已启动"
    
    # 前台守护
    $Global:TestData.Jobs.Guardian = Start-Job -Name "ForegroundGuardian" -ScriptBlock {
        param($PackageName, $LaunchComponent, $LogFile, $Interval)
        try {
            while ($true) {
                $r = & adb shell dumpsys activity activities | Select-String "mResumedActivity"
                if ($r -and $r -notmatch $PackageName) {
                    $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
                    "[$ts] App lost foreground. Guardian pulling back..." | Out-File -FilePath $LogFile -Append -Encoding UTF8
                    # 使用真实解析到的可启动组件（更稳，不依赖 MainActivity 配置）
                    if ($LaunchComponent) {
                        & adb shell am start -W -n $LaunchComponent 2>&1 | Out-Null
                    }
                }
                Start-Sleep -Seconds $Interval
            }
        }
        catch {}
    } -ArgumentList $Config.PackageName, $Global:TestData.LaunchComponent, $Global:TestData.LogFiles.Guardian, $Config.GuardianInterval
    Write-Sub "✓ 前台守护已启动"
    
    Start-Sleep -Seconds 2
    Write-Host ""
    
    Write-Step "[9/11] 开始 Monkey 测试..." "Info"
    $estimatedMin = [int](($Config.EventCount * $Config.Throttle) / 60000)
    Write-Sub "预计测试时长: 约 $estimatedMin 分钟"
    Write-Host ""
    
    # 种子处理：-1 表示随机生成，其他正整数为固定种子（可复现）
    if ($Config.Seed -lt 0) {
        $actualSeed = Get-Random -Minimum 1 -Maximum 2147483647
        Write-Sub "随机种子模式: 本次生成种子 = $actualSeed（记录于报告中，可用于复现）"
    }
    else {
        $actualSeed = $Config.Seed
        Write-Sub "固定种子模式: seed = $actualSeed"
    }

    # 若设备支持 --pkg-whitelist-file，则推送仅包含目标包名的白名单文件，进一步限制事件只落在本应用
    $whitelistArg = ""
    if (Test-MonkeyWhitelistSupport) {
        $wlPath = Prepare-MonkeyWhitelist -pkg $Config.PackageName
        if ($wlPath) { $whitelistArg = " --pkg-whitelist-file $wlPath" }
    }

    $monkeyShellCmd = "monkey -p $($Config.PackageName) -s $actualSeed --throttle $($Config.Throttle) " +
    "--pct-touch $($Config.Events.Touch) --pct-motion $($Config.Events.Motion) " +
    "--pct-nav $($Config.Events.Nav) --pct-majornav $($Config.Events.MajorNav) " +
    "--pct-syskeys $($Config.Events.SysKeys) --pct-appswitch $($Config.Events.AppSwitch) " +
    "--ignore-crashes --ignore-timeouts --ignore-security-exceptions --ignore-native-crashes" + $whitelistArg +
    " -v -v -v $($Config.EventCount)"
    
    $Global:TestData.Jobs.Monkey = Start-Job -Name "MonkeyTest" -ScriptBlock {
        param($ShellCmd, $LogFile)
        try {
            & adb shell $ShellCmd 2>&1 | Out-File -FilePath $LogFile -Encoding UTF8
        }
        catch {
            $_.Exception.Message | Out-File -FilePath $LogFile -Append -Encoding UTF8
        }
    } -ArgumentList $monkeyShellCmd, $Global:TestData.LogFiles.Monkey
    
    # 注册 Ctrl+C 处理器，实现安全中断并继续后续流程
    $Global:CtrlCHandler = [System.ConsoleCancelEventHandler] { param($consoleSender, $consoleCancelEventArgs) $consoleCancelEventArgs.Cancel = $true; $Global:TestData.UserStopped = $true }
    try { [Console]::add_CancelKeyPress($Global:CtrlCHandler) } catch {}
    
    Write-Host "  测试进行中... (按 Y 可中止并生成报告)" -ForegroundColor Green
    $spin = '|', '/', '-', '\'
    $i = 0

    # 【修法1核心】结束判定：本地 Job 已停止 且 设备端无 monkey PID 才算真正结束
    $lastOfflineWarn = [datetime]::MinValue
    # 【新增】异常留证：检测到 ANR/Crash/OOM 信号文件新增行后，后台生成 bugreport.zip（不停止 monkey）
    $lastAnrSignalCount = 0
    $lastCrashSignalCount = 0
    $lastOomSignalCount = 0
    $captureIndex = 0
    $bugreportCreatedCount = 0
    $lastBugreportAt = @{
        ANR   = [datetime]::MinValue
        Crash = [datetime]::MinValue
        OOM   = [datetime]::MinValue
    }
    while ($true) {
        if ($Global:TestData.UserStopped) {
            Write-Host "`r  接收到中止请求，正在停止 Monkey...   " -NoNewline -ForegroundColor Yellow
            Write-Host ""
            try { Stop-MonkeyProc } catch { Write-Sub "终止 Monkey 时出错: $_" 'Red' }
            break
        }
        if ([Console]::KeyAvailable) {
            $k = [Console]::ReadKey($true)
            if ($k.Key -eq [ConsoleKey]::Y) {
                $Global:TestData.UserStopped = $true
                continue
            }
        }

        $deviceOnline = Test-DeviceOnline
        if (-not $deviceOnline) {
            # 避免刷屏：每 30 秒提示一次断连
            if ((Get-Date) - $lastOfflineWarn -gt [TimeSpan]::FromSeconds(30)) {
                Write-Sub "⚠ 检测到 ADB 断连（no devices）。脚本将等待设备恢复；设备端 Monkey 可能仍在运行。" 'Yellow'
                $lastOfflineWarn = Get-Date
            }
        }
        else {
            # 信号检测（不阻塞主循环）：按冷却时间触发 bugreport，避免刷屏
            try {
                $cooldown = [TimeSpan]::FromSeconds([int]$Config.BugreportCooldownSec)
                $now = Get-Date
                $maxBugs = [int]$Config.MaxBugreports
                $allowBugreport = ($maxBugs -le 0) -or ($bugreportCreatedCount -lt $maxBugs)

                if (-not $allowBugreport) {
                    if (Test-Path $Global:TestData.LogFiles.AnrSignal)   { $lastAnrSignalCount   = (Get-Content $Global:TestData.LogFiles.AnrSignal   -ErrorAction SilentlyContinue | Measure-Object).Count }
                    if (Test-Path $Global:TestData.LogFiles.CrashSignal) { $lastCrashSignalCount = (Get-Content $Global:TestData.LogFiles.CrashSignal -ErrorAction SilentlyContinue | Measure-Object).Count }
                    if (Test-Path $Global:TestData.LogFiles.OomSignal)   { $lastOomSignalCount   = (Get-Content $Global:TestData.LogFiles.OomSignal   -ErrorAction SilentlyContinue | Measure-Object).Count }
                }
                else {
                    if (Test-Path $Global:TestData.LogFiles.AnrSignal) {
                        $curCount = (Get-Content $Global:TestData.LogFiles.AnrSignal -ErrorAction SilentlyContinue | Measure-Object).Count
                        if ($curCount -gt $lastAnrSignalCount -and ($now - $lastBugreportAt.ANR) -ge $cooldown) {
                            $lastAnrSignalCount = $curCount
                            $lastBugreportAt.ANR = $now
                            $captureIndex++
                            $zip = Join-Path $Global:TestData.LogFiles.BugreportDir ("bugreport_anr_{0}_{1}.zip" -f $Global:TestData.Timestamp, $captureIndex)
                            $started = Start-BugreportCapture -OutZipPath $zip
                            if ($started) { Write-Sub "⚠ 检测到 ANR 信号，已后台生成 bugreport: $zip" 'Yellow' }
                            else { Write-Sub "⚠ 检测到 ANR 信号，但 bugreport 任务正在运行或启动失败（将继续监测）" 'Yellow' }
                            if ($started) { $bugreportCreatedCount++ }
                        }
                        elseif ($curCount -gt $lastAnrSignalCount) {
                            $lastAnrSignalCount = $curCount
                        }
                    }

                    if (Test-Path $Global:TestData.LogFiles.CrashSignal) {
                        $curCount = (Get-Content $Global:TestData.LogFiles.CrashSignal -ErrorAction SilentlyContinue | Measure-Object).Count
                        if ($curCount -gt $lastCrashSignalCount -and ($now - $lastBugreportAt.Crash) -ge $cooldown) {
                            $lastCrashSignalCount = $curCount
                            $lastBugreportAt.Crash = $now
                            $captureIndex++
                            $zip = Join-Path $Global:TestData.LogFiles.BugreportDir ("bugreport_crash_{0}_{1}.zip" -f $Global:TestData.Timestamp, $captureIndex)
                            $started = Start-BugreportCapture -OutZipPath $zip
                            if ($started) { Write-Sub "⚠ 检测到 Crash 线索，已后台生成 bugreport: $zip" 'Yellow' }
                            else { Write-Sub "⚠ 检测到 Crash 线索，但 bugreport 任务正在运行或启动失败（将继续监测）" 'Yellow' }
                            if ($started) { $bugreportCreatedCount++ }
                        }
                        elseif ($curCount -gt $lastCrashSignalCount) {
                            $lastCrashSignalCount = $curCount
                        }
                    }

                    if (Test-Path $Global:TestData.LogFiles.OomSignal) {
                        $curCount = (Get-Content $Global:TestData.LogFiles.OomSignal -ErrorAction SilentlyContinue | Measure-Object).Count
                        if ($curCount -gt $lastOomSignalCount -and ($now - $lastBugreportAt.OOM) -ge $cooldown) {
                            $lastOomSignalCount = $curCount
                            $lastBugreportAt.OOM = $now
                            $captureIndex++
                            $zip = Join-Path $Global:TestData.LogFiles.BugreportDir ("bugreport_oom_{0}_{1}.zip" -f $Global:TestData.Timestamp, $captureIndex)
                            $started = Start-BugreportCapture -OutZipPath $zip
                            if ($started) { Write-Sub "⚠ 检测到 OOM/被杀 线索，已后台生成 bugreport: $zip" 'Yellow' }
                            else { Write-Sub "⚠ 检测到 OOM/被杀 线索，但 bugreport 任务正在运行或启动失败（将继续监测）" 'Yellow' }
                            if ($started) { $bugreportCreatedCount++ }
                        }
                        elseif ($curCount -gt $lastOomSignalCount) {
                            $lastOomSignalCount = $curCount
                        }
                    }
                }
            } catch {}
        }

        $monkeyPid = if ($deviceOnline) { Get-MonkeyPidSafe } else { $null }
        $j = Get-Job -Name "MonkeyTest" -ErrorAction SilentlyContinue | Select-Object -First 1
        $jobRunning = ($j -and $j.State -eq 'Running')

        if (-not $jobRunning -and -not $monkeyPid) { break }

        Write-Host "`r  进度: $($spin[$i])  " -NoNewline -ForegroundColor Cyan
        $i = ($i + 1) % $spin.Length
        Start-Sleep -Seconds 1
    }

    Write-Host "`r                 `r" -NoNewline
    if ($Global:TestData.UserStopped) {
        Write-Step "[手动中止] Monkey 测试已停止" "Warning"
    }
    else {
        Write-Step "[自动完成] Monkey 测试已结束" "Success"
    }
    Write-Host ""
    try { if ($Global:CtrlCHandler) { [Console]::remove_CancelKeyPress($Global:CtrlCHandler) } } catch {}
    
    Write-Step "[10/11] 正在停止所有后台进程..." "Info"

    # 【修法1增强】断连时先等待设备恢复，避免 stop 失败导致 monkey 残留
    $waitSec = 60
    $waited = 0
    while (-not (Test-DeviceOnline) -and $waited -lt $waitSec) {
        if ($waited -eq 0) { Write-Sub "检测到设备未连接，等待最多 $waitSec 秒后再尝试终止 Monkey..." 'Yellow' }
        Start-Sleep -Seconds 2
        $waited += 2
    }

    try { Stop-MonkeyProc } catch { Write-Sub "停止进程时出错: $_" 'Yellow' }
    
    # 先等待 Monkey 后台任务自然退出，避免日志文件仍被占用
    try {
        $monkeyJob = Get-Job -Name "MonkeyTest" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($monkeyJob) {
            Write-Sub "等待 Monkey 后台任务退出..." 'Gray'
            Wait-Job -Id $monkeyJob.Id -Timeout 15 | Out-Null
            try { $monkeyJob | Remove-Job -Force -ErrorAction SilentlyContinue } catch {}
        }
    }
    catch {}
    
    Stop-AllJobs
    Start-Sleep -Seconds 3
    Write-Sub "✓ 后台任务已停止" 'Green'

    # 【新增】Crash 留证：拉取 tombstones（你设备已验证可 pull）
    try {
        Write-Sub "正在拉取 tombstones（用于定位 native crash）..." 'Gray'
        $okTb = Pull-Tombstones -LocalDir $Global:TestData.LogFiles.TombstonesDir
        if ($okTb) { Write-Sub "✓ tombstones 已保存: $($Global:TestData.LogFiles.TombstonesDir)" 'Green' }
        else { Write-Sub "⚠ tombstones 拉取失败（可能权限不足/设备断连）" 'Yellow' }
    } catch {}
    
    # 等待 Monkey 日志完成写入（最多等待 5 秒）
    if ($Global:TestData.LogFiles.Monkey) {
        Write-Sub "等待 Monkey 日志写入完成..." 'Gray'
        $timeout = 5
        $elapsed = 0
        while ($elapsed -lt $timeout) {
            if (Test-Path $Global:TestData.LogFiles.Monkey) {
                try {
                    $fileSize = (Get-Item $Global:TestData.LogFiles.Monkey -ErrorAction Stop).Length
                    if ($fileSize -gt 0) {
                        Write-Sub "✓ Monkey 日志已保存 ($([math]::Round($fileSize/1KB, 2)) KB)" 'Green'
                        break
                    }
                }
                catch {}
            }
            Start-Sleep -Milliseconds 500
            $elapsed += 0.5
        }
        
        if (-not (Test-Path $Global:TestData.LogFiles.Monkey)) {
            Write-Sub "⚠ Monkey 日志文件未生成" 'Yellow'
        }
    }
    
    # 清理空目录（没有异常时不留空文件夹，避免困惑）
    foreach ($dir in @($Global:TestData.LogFiles.BugreportDir, $Global:TestData.LogFiles.TombstonesDir)) {
        try {
            if ((Test-Path $dir) -and @(Get-ChildItem -Path $dir -Recurse -File -ErrorAction SilentlyContinue).Count -eq 0) {
                Remove-Item $dir -Recurse -Force -ErrorAction SilentlyContinue
                Write-Sub "已清理空目录: $(Split-Path $dir -Leaf)" 'Gray'
            }
        } catch {}
    }

    Write-Host ""
    
    Write-Step "[11/11] 恢复设备设置..." "Info"
    try { & adb shell svc power stayon false 2>&1 | Out-Null } catch {}
    Write-Sub "✓ 已恢复屏幕休眠设置"
    Write-Host ""
    
    # ========================================================================
    # 结果分析（仅 Crash/ANR/OOM）
    # ========================================================================
    Write-Host ""
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host "  开始分析测试结果..." -ForegroundColor Cyan
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host ""
    
    $monkeyContent = if (Test-Path $Global:TestData.LogFiles.Monkey) { 
        Get-Content $Global:TestData.LogFiles.Monkey -ErrorAction SilentlyContinue 
    }
    else { @() }
    
    $pkgEscaped = [regex]::Escape($Config.PackageName)
    $crashCount = if ($monkeyContent.Count -gt 0) {
        ($monkeyContent | Select-String -Pattern ("CRASH\s*[: ]\s*{0}" -f $pkgEscaped) | Measure-Object).Count
    }
    else { 0 }
    
    $anrCount = if ($monkeyContent.Count -gt 0) {
        ($monkeyContent | Select-String -Pattern ("ANR in\s+{0}|NOT RESPONDING.*{0}" -f $pkgEscaped) | Measure-Object).Count
    }
    else { 0 }
    $eventsLine = $monkeyContent | Select-String "Events injected" | Select-Object -First 1
    $eventsCompleted = if ($eventsLine -and $eventsLine -match 'Events injected:\s*(\d+)') { 
        $matches[1] 
    }
    else { 
        "未知" 
    }
    
    Write-Sub "Crash: $crashCount 次, ANR: $anrCount 次, 完成事件: $eventsCompleted"
    
    # logcat 侧统计（用于补全 monkey ignore 导致的漏报）
    $logcatIssues = Measure-LogcatIssues -LogFile $Global:TestData.LogFiles.Logcat -PackageName $Config.PackageName -AppPid $Global:TestData.AppPID
    Write-Sub "Logcat ANR: $($logcatIssues.ANR) 次, Java Crash: $($logcatIssues.JavaCrash) 次, Native Crash: $($logcatIssues.NativeCrash) 次, Flutter Crash: $($logcatIssues.FlutterCrash) 次, Java OOM: $($logcatIssues.OOM) 次, Native OOM: $($logcatIssues.NativeOOM) 次, LMK被杀: $($logcatIssues.Killed) 次"
    
    Write-Host ""
    
    # ========================================================================
    # 生成详细测试报告
    # ========================================================================
    # 评级：三项都综合 monkey + logcat（取较大值，避免漏报）
    $finalCrash = [int]([Math]::Max($crashCount, $logcatIssues.JavaCrash + $logcatIssues.NativeCrash + $logcatIssues.FlutterCrash))
    $finalANR   = [int]([Math]::Max($anrCount, $logcatIssues.ANR))
    $finalOOM   = [int]([Math]::Max(0, $logcatIssues.OOM + $logcatIssues.NativeOOM + $logcatIssues.Killed))

    $ratings = Get-TestRating -Crash $finalCrash -ANR $finalANR -OOM $finalOOM
    
    $reportContent = @"
============================================================
       Android Monkey 测试报告
       Crash/ANR/OOM 检测
============================================================
测试时间: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
测试包名: $($Config.PackageName)
设备型号: $deviceModel
系统版本: Android $androidVersion
时间戳: $($Global:TestData.Timestamp)

============================================================
                测试执行情况
============================================================
计划事件数: $($Config.EventCount)
实际完成数: $eventsCompleted
事件间隔: $($Config.Throttle) ms
随机种子: $actualSeed$(if ($Config.Seed -lt 0) { " (随机生成，可用于复现)" } else { " (固定)" })

============================================================
                测试结果
============================================================
Crash 崩溃: $finalCrash 次
ANR 无响应: $finalANR 次
OOM 内存溢出: $finalOOM 次

"@

    # 如果有问题，生成详细的排查指引
    if ($finalCrash -gt 0 -or $finalANR -gt 0 -or $finalOOM -gt 0) {
        $reportContent += @"
============================================================
                问题排查指引
============================================================

"@
        
        if ($finalCrash -gt 0) {
            $reportContent += @"
【Crash 崩溃 - $finalCrash 次】

  1. 快速定位时间点
     文件: signal_crash_$($Global:TestData.Timestamp).log
     说明: 每行记录一次崩溃的时间戳，用它定位到 logcat 的具体时间段
     
  2. 查看详细堆栈（最重要）
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "FATAL EXCEPTION" 或 "AndroidRuntime" 或 "$($Config.PackageName)" 或 "Caused by:"
     说明: 搜到后往下看完整堆栈，重点看第一个 "Caused by:"
     
  3. 对照 Monkey 操作
     文件: monkey_$($Global:TestData.Timestamp).log
     搜索: "CRASH:" 或 "Events injected"
     说明: 看崩溃时 Monkey 注入到第几个事件，方便复现
     
  4. Flutter/Dart 层崩溃（如有）
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "E/flutter" 或 "Unhandled Exception" 或 "ERROR:flutter/runtime"
     说明: 本次检测到 $($logcatIssues.FlutterCrash) 个 Dart 层异常（不走 FATAL EXCEPTION 路径）
     
  5. Native 崩溃留证（如有）
     目录: tombstones_$($Global:TestData.Timestamp)\
     说明: 本次检测到 $($logcatIssues.NativeCrash) 个可归属到应用且已去重的 native 崩溃

"@
        }
        
        if ($finalANR -gt 0) {
            $reportContent += @"
【ANR 无响应 - $finalANR 次】

  1. 快速定位时间点
     文件: signal_anr_$($Global:TestData.Timestamp).log
     说明: 每行记录一次 ANR 的时间戳
     
  2. 查看详细堆栈（优先）
     目录: bugreports_$($Global:TestData.Timestamp)\
     说明: 解压 bugreport_anr_*.zip，搜索 "am_anr" 或 "traces" 或 "ANR in $($Config.PackageName)"
     
  3. 查看 logcat 线索
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "ANR in $($Config.PackageName)" 或 "NOT RESPONDING" 或 "Input dispatching timed out"
     说明: 定位到 ANR 发生时间，往前看主线程在做什么

"@
        }
        
        if ($finalOOM -gt 0) {
            $reportContent += @"
【OOM 内存溢出 - $finalOOM 次】
  (Java OOM: $($logcatIssues.OOM) / Native OOM: $($logcatIssues.NativeOOM) / LMK被杀: $($logcatIssues.Killed))

  1. 快速定位时间点
     文件: signal_oom_$($Global:TestData.Timestamp).log
     说明: 每行带 [JAVA_OOM] / [NATIVE_OOM] / [LMK] / [KILLED] 标签，快速区分类型
     
  2. Java Heap OOM（如有 $($logcatIssues.OOM) 次）
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "OutOfMemoryError"
     说明: 搜到后看 "Caused by:" 确认是 Bitmap、数组还是其他 Java 对象
     
  3. Native Heap OOM / Flutter 渲染引擎（如有 $($logcatIssues.NativeOOM) 次）
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "alloc failed" 或 "mmap failed" 或 "Skia Error" 或 "Out of memory"
     说明: Flutter 的 Skia/Impeller 渲染走 Native Heap，不抛 OutOfMemoryError
     
  4. LMK 被系统杀（如有 $($logcatIssues.Killed) 次）
     文件: logcat_$($Global:TestData.Timestamp).log
     搜索: "lowmemorykiller" 或 "lmkd" 或 "am_kill" 或 "has died"
     说明: 进程被低内存杀手终止，通常是 Native Heap 持续增长的最终结果
     
  5. 查看内存趋势
     文件: meminfo_$($Global:TestData.Timestamp).log
     说明: 重点关注 "Native Heap" 列是否持续增长（Flutter 应用的典型内存泄漏模式）

"@
        }
    }
    else {
        $reportContent += @"
============================================================
                问题排查指引
============================================================
✓ 未发现 Crash/ANR/OOM 问题，应用稳定性良好！

"@
    }
    
    $logPathLines = @(
        "Monkey 日志: $($Global:TestData.LogFiles.Monkey)"
        "Logcat 日志: $($Global:TestData.LogFiles.Logcat)"
        "Meminfo 采样: $($Global:TestData.LogFiles.Meminfo)"
    )
    if (Test-Path $Global:TestData.LogFiles.BugreportDir) {
        $logPathLines += "Bugreport 目录: $($Global:TestData.LogFiles.BugreportDir)"
    }
    if (Test-Path $Global:TestData.LogFiles.TombstonesDir) {
        $logPathLines += "Tombstones 目录: $($Global:TestData.LogFiles.TombstonesDir)"
    }
    $logPathBlock = $logPathLines -join "`r`n"

    $reportContent += @"
============================================================
                日志文件路径
============================================================
$logPathBlock

============================================================
"@

    $passCount = 0
    if ($finalCrash -eq 0) { $passCount++ }
    if ($finalANR -eq 0) { $passCount++ }
    if ($finalOOM -eq 0) { $passCount++ }
    
    $overallStatus = if ($passCount -eq 3) {
        "通过 - 无 Crash/ANR/OOM，可以发布"
    }
    elseif ($passCount -ge 2) {
        "需修复 - 存在稳定性问题"
    }
    else {
        "严重 - 不建议发布"
    }

    $bugreportSummary = ""
    try {
        $bugCount = 0
        if (Test-Path $Global:TestData.LogFiles.BugreportDir) {
            $bugCount = @(Get-ChildItem -Path $Global:TestData.LogFiles.BugreportDir -Filter "*.zip" -File -ErrorAction SilentlyContinue).Count
        }
        if ($bugCount -gt 0 -or $finalCrash -gt 0 -or $finalANR -gt 0 -or $finalOOM -gt 0) {
            $bugreportSummary = "`r`nBugreport 自动留证: $bugCount/$($Config.MaxBugreports) (冷却间隔: $($Config.BugreportCooldownSec)秒)"
        }
    } catch {}

    $reportContent += @"

============================================================
                测试总结
============================================================

评级: $overallStatus (通过率: $passCount/3)$bugreportSummary

============================================================
"@
    
    $reportContent | Out-File -FilePath $Global:TestData.LogFiles.Report -Encoding UTF8
    Write-Host ""
    Write-Host ("=" * 64) -ForegroundColor Green
    Write-Host "  ✓ 测试完成！报告已生成" -ForegroundColor Green
    Write-Host ("=" * 64) -ForegroundColor Green
    Write-Host ""
    
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host "                关键指标总览" -ForegroundColor Cyan
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host ""
    Write-Host "【必测项目】" -ForegroundColor Yellow
    Write-Host "  Crash 崩溃: $finalCrash 次  [$($ratings.Crash)]" -ForegroundColor $(if ($finalCrash -eq 0) { 'Green' }else { 'Red' })
    Write-Host "  ANR 无响应: $finalANR 次  [$($ratings.ANR)]" -ForegroundColor $(if ($finalANR -eq 0) { 'Green' }else { 'Red' })
    Write-Host "  OOM 内存溢出: $finalOOM 次  [$($ratings.OOM)]" -ForegroundColor $(if ($finalOOM -eq 0) { 'Green' }else { 'Red' })
    Write-Host ""
    
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host "总体评级:" -ForegroundColor Cyan
    Write-Host "  $overallStatus" -ForegroundColor $(if ($passCount -eq 3) { 'Green' }else { 'Yellow' })
    Write-Host ("=" * 64) -ForegroundColor Cyan
    Write-Host ""
    Write-Host "日志目录: $($Config.LogDir)" -ForegroundColor Gray
    Write-Host "详细报告: $($Global:TestData.LogFiles.Report)" -ForegroundColor Gray
    Write-Host ""
    
    $openReport = Read-Host "是否打开测试报告？(Y/N)"
    if ($openReport -ieq "Y") {
        Start-Process notepad.exe -ArgumentList $Global:TestData.LogFiles.Report
    }
    
    $openFolder = Read-Host "是否打开日志目录？(Y/N)"
    if ($openFolder -ieq "Y") {
        Start-Process explorer.exe -ArgumentList $Config.LogDir
    }
    
}
catch {
    Write-Host ""
    Write-Step "[致命错误] $_" "Error"
    Write-Host $_.ScriptStackTrace -ForegroundColor DarkRed
    try { if ($Global:CtrlCHandler) { [Console]::remove_CancelKeyPress($Global:CtrlCHandler) } } catch {}
    try { Stop-MonkeyProc } catch {}
    Stop-AllJobs
    try { & adb shell svc power stayon false 2>&1 | Out-Null }catch {}
    Write-Host ""
    Write-Host "按任意键退出..." -ForegroundColor Gray
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit 1
}

Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")


