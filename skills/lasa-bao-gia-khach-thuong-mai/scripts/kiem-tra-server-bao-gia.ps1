[CmdletBinding()]
param(
    [datetime]$NgayLap = (Get-Date),
    [string]$GocDuLieuChung,
    [switch]$KiemTraGhi
)

$ErrorActionPreference = 'Stop'

function ConvertTo-NormalizedName {
    param([string]$Name)

    $decomposed = $Name.Normalize([Text.NormalizationForm]::FormD)
    return ($decomposed -replace '\p{Mn}', '' -creplace 'đ', 'd' -creplace 'Đ', 'D')
}

$standardShare = '\\lasaserver\00. du lieu chung'
if ($GocDuLieuChung) {
    $shareCandidates = @($GocDuLieuChung)
} else {
    $shareCandidates = @(
        Get-PSDrive -PSProvider FileSystem |
            Where-Object {
                $_.Name -match '^[A-Z]$' -and
                ($_.DisplayRoot -eq $standardShare -or $_.Root -eq $standardShare)
            } |
            Sort-Object Name |
            ForEach-Object { '{0}:\' -f $_.Name }
    ) + @($standardShare)
}

$quoteRelativePath = '10. DU LIEU CHUNG LASA\09. BÁO GIÁ'
$quoteRoot = $null
$accessIssues = @()
foreach ($candidate in $shareCandidates) {
    try {
        $candidateRoot = Join-Path -Path $candidate -ChildPath $quoteRelativePath
        $rootItem = Get-Item -LiteralPath $candidateRoot
        if (-not $rootItem.PSIsContainer) {
            throw 'Đường dẫn không phải thư mục.'
        }
        $yearDirectories = @(Get-ChildItem -LiteralPath $rootItem.FullName -Directory)
        $quoteRoot = $rootItem.FullName
        break
    } catch {
        $accessIssues += ('{0} ({1})' -f $candidate, $_.Exception.Message)
    }
}
if (-not $quoteRoot) {
    throw ('Không đọc được gốc báo giá LASA. Các đường dẫn đã kiểm tra gồm {0}' -f ($accessIssues -join ' | '))
}

$year = $NgayLap.ToString('yyyy', [Globalization.CultureInfo]::InvariantCulture)
$month = $NgayLap.ToString('MM', [Globalization.CultureInfo]::InvariantCulture)
$yearFolderPattern = '^(?:\d+\s*\.\s*)?BAO\s+GIA\s+NAM\s+' + $year + '$'
$yearMatches = @($yearDirectories | Where-Object {
    (ConvertTo-NormalizedName $_.Name) -match $yearFolderPattern
})
if ($yearMatches.Count -gt 1) {
    throw ('Có nhiều thư mục báo giá cho năm {0} trong {1}. Cần xác nhận thư mục chính thức.' -f $year, $quoteRoot)
}

$yearPath = $null
$monthPath = $null
$lastQuote = $null
$nextQuote = $null
$writeCheck = 'Chưa yêu cầu thử quyền ghi.'
$scope = 'Thiếu thư mục năm.'

if ($yearMatches.Count -eq 1) {
    $yearPath = $yearMatches[0].FullName
    $monthFolder = 'T{0}.{1}' -f $month, $year
    $monthPath = Join-Path -Path $yearPath -ChildPath $monthFolder
    $availableMonth = @(Get-ChildItem -LiteralPath $yearPath -Directory |
        Where-Object Name -eq $monthFolder)
    $scope = 'Thiếu thư mục tháng.'

    if ($availableMonth.Count -eq 1) {
        $monthPath = $availableMonth[0].FullName
        $files = @(Get-ChildItem -LiteralPath $monthPath -File -Force |
            Where-Object { $_.Extension -in '.xls', '.xlsx', '.xlsm', '.xlsb', '.pdf' })
        $numberPattern = '\bBAO\s+GIA\s+SO\s*[-.:]?\s*(?<quote>' + $month + '\d{3})(?!\d)'
        $sequences = @(
            foreach ($file in $files) {
                $fileName = ConvertTo-NormalizedName $file.BaseName
                if ($fileName -match $numberPattern) {
                    [int]$Matches['quote'].Substring(2)
                }
            }
        )
        $scope = 'Đọc được thư mục tháng.'
        if ($sequences.Count -gt 0) {
            $maxSequence = ($sequences | Measure-Object -Maximum).Maximum
            $lastQuote = '{0}{1:D3}' -f $month, [int]$maxSequence
            if ($maxSequence -lt 999) {
                $nextQuote = '{0}{1:D3}' -f $month, [int]($maxSequence + 1)
            } else {
                $scope = 'Tháng đã có số thứ tự 999. Cần Kinh doanh xác nhận cách đánh số tiếp theo.'
            }
        } elseif ($files.Count -eq 0) {
            $nextQuote = '{0}001' -f $month
        } else {
            $scope = 'Thư mục có Excel/PDF nhưng tên file không cho biết số hợp lệ của tháng. Cần đối chiếu trước khi cấp số.'
        }

        if ($KiemTraGhi) {
            $probePath = Join-Path -Path $monthPath -ChildPath ('.lasa-kiem-tra-ghi-{0}.tmp' -f [guid]::NewGuid().ToString('N'))
            try {
                $stream = [IO.FileStream]::new(
                    $probePath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write,
                    [IO.FileShare]::None, 4096, [IO.FileOptions]::DeleteOnClose
                )
                try {
                    $stream.WriteByte(0)
                    $stream.Flush()
                } finally {
                    $stream.Dispose()
                }
                $writeCheck = 'Đã xác minh ghi bằng tệp tạm tự xóa.'
            } catch {
                $writeCheck = 'Chưa xác minh được quyền ghi bằng tệp tạm. ' + $_.Exception.Message
            }
        }
    }
}

[pscustomobject]@{
    GocDuLieuChung = $candidate
    GocBaoGia = $quoteRoot
    NgayLap = $NgayLap.ToString('yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture)
    ThuMucNam = $yearPath
    ThuMucThang = $monthPath
    TrangThai = $scope
    KiemTraGhi = $writeCheck
    SoLonNhat = $lastQuote
    SoTiepTheoThamKhao = $nextQuote
}
