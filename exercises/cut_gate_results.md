# Kiểm tra bốn phương án cắt giảm chi phí

## Cascade Haiku → Sonnet tại ngưỡng 0.6

```text
Ứng viên: cascade Haiku → Sonnet, ngưỡng 0.6
  eval 0.905 (baseline 0.920) | p95 latency 3900 ms | p95 TTFT 700 ms | cost thay đổi -76%
  => PASS
Exit code = 0
```

## Dùng Haiku cho mọi ticket

```text
Ứng viên: 100% Haiku 5.5
  eval 0.818 (baseline 0.920) | p95 latency 1900 ms | p95 TTFT 300 ms | cost thay đổi -94%
  - FAIL [eval_below_min] eval score dưới ngưỡng tối thiểu
  - FAIL [eval_regression] eval score giảm quá mức cho phép so với baseline
Exit code = 1
```

## Scale-to-zero ban đêm

```text
Ứng viên: self-hosted, scale-to-zero ban đêm
  eval 0.920 (baseline 0.920) | p95 latency 9400 ms | p95 TTFT 8900 ms | cost thay đổi -17%
  - FAIL [latency_p95] p95 latency vượt SLO
  - FAIL [ttft_p95] p95 time-to-first-token vượt SLO
Exit code = 1
```

## Đặt mã đơn hàng ở đầu prompt

```text
Ứng viên: bật prompt cache nhưng đặt order ID lên đầu prompt
  eval 0.920 (baseline 0.920) | p95 latency 3350 ms | p95 TTFT 560 ms | cost thay đổi +11%
  - FAIL [no_savings] cost per resolved ticket không giảm
Exit code = 1
```
