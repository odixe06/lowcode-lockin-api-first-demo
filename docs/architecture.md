# Kiến trúc demo 1

## Ranh giới trách nhiệm

UI A chỉ render form và proxy request. UI B gọi trực tiếp API. API nắm validation và SQLite. Việc tách database khỏi Node-RED ở đây là tách quyền sở hữu và process. SQLite vẫn là file gắn với backend, không phải database server nằm trên máy khác.

```mermaid
sequenceDiagram
 participant U as Browser UI A
 participant N as Node-RED proxy
 participant P as Python API
 participant D as SQLite
 U->>N: POST /proxy/tickets với title
 N->>P: POST /tickets
 P->>P: Trim và validate
 P->>D: INSERT và commit
 D-->>P: Hoàn tất
 P-->>N: 201 và ticket có UUID
 N-->>U: Status và body từ API
```

UI B bỏ qua Node-RED và gọi cùng Python API. CORS không cần cho đường đi này vì HTML B được API phục vụ cùng origin. Dừng A không dừng API hoặc database.

## Skeleton

- `api/server.py`: HTTP handler và SQLite repository tối thiểu.
- `ui/index.html`: form và danh sách UI B.
- `nodered/flows.json`: UI A và proxy GET, POST.
- `openapi.json`: contract 3.0.3 của ticket API.
- `scripts/run_local.py`: launcher cho UI A và API.
- `scripts/runtime_support.py`: lifecycle process, HTTP client và ghi bằng chứng.
- `scripts/check_demo.py`: migration drill tự động.
- `test_api.py`: API contract, validation và persistence.
- `docs/test-plan.md`, `docs/migration.md`: kế hoạch và thao tác.

Python dùng standard library. Node-RED pin 4.1.0. Compose có cấu hình port trong `.env.example`. Local launcher có cờ `--api-port`, `--ui-port`, `--state`.

## Dữ liệu và tính bất biến

Ticket chỉ có id, title, status và created_at. Sau khi thay UI, ticket cũ phải giữ nguyên bốn trường. Khi tạo thêm, tập cũ phải là tập con không thay đổi của tập mới. Sau restart API, toàn bộ tập mới phải còn nguyên. Không dùng hash file SQLite đang hoạt động làm bằng chứng duy nhất vì thay đổi vật lý file không đồng nghĩa thay đổi logic dữ liệu.

Nguồn kỹ thuật: [SQLite Python](https://docs.python.org/3/library/sqlite3.html), [Node-RED settings](https://nodered.org/docs/user-guide/runtime/settings-file). Phần trách nhiệm module là kiến trúc của repo này.
