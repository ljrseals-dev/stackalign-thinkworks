# Bill of Materials (Reference SKU)

| Subsystem     | Spec                                      | Qty |
|---------------|-------------------------------------------|-----|
| Chassis       | 4U 19" passive backplane                  | 1   |
| Backplane     | PCIe 6.0 / CXL 3.0 switch                 | 1   |
| Host          | 2× x86-64/ARM + BMC + TPM 2.0             | 1   |
| LLM cards     | ≥80 GB HBM3e each                         | 4   |
| ASR cards     | TW-ASR-A ≥100 TOPS INT8                   | 2   |
| ROM module    | TW-ROM-W CXL 3.0                          | 1   |
| DPU           | 2× 800G RoCE                              | 2   |
| NVMe          | Gen5 U.2 ≥30 TB total                     | 8   |
| PSU           | 3 kW N+1                                  | 4   |
| Fans          | Hot-swap modules                          | 8   |

Total power envelope ~4.4 kW typical, within 9.6 kW usable (12 kW × 0.8).
