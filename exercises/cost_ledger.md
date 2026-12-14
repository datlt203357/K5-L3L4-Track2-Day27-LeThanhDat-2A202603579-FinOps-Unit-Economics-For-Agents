# Cost ledger cho 100 ticket mỗi cấu hình

| Cấu hình | Model calls | Agent giải quyết | LLM | Tool | Nhân viên | Tổng | USD/ticket giải quyết |
|---|---:|---:|---:|---:|---:|---:|---:|
| A · Sonnet | 300 | 92/100 | $3.00 | $0.20 | $12.00 | $15.20 | $0.1652 |
| B · Haiku | 400 | 70/100 | $0.20 | $0.20 | $45.00 | $45.40 | $0.6486 |

## Kết quả chạy bài 1

```text
Request RAG (Sonnet 5.5, không cache): $0.0214
A · Sonnet: $0.0100/call, $0.1652/resolved ticket
B · Haiku : $0.0005/call, $0.6486/resolved ticket
```
