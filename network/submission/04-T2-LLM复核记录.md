# T2 · LLM 抽取关系复核记录（62 条）

- 复核对象：`data/llm_output/t2-cve-attack_agent_llm.json` 中 30 篇语料的 62 条关系（对应 95 个实体）。
- 生成日期：2026-12-17。模型/工具：DeepSeek Harness 会话模型 `deepseek-flash`（对话式生成，非 API 直调；通过 `--from-file` 导入）。
- 复核口径：逐条检查 evidence 是否为语料原文子串（`kgc.llm --from-file` 已校验证据缺失 0/62、越界 0），并判断 head/relation/tail 是否被证据句直接支持。
- 自动校验（2026-12-18）：62/62 条 evidence 均为对应语料中的连续原文子串；62/62 条 source/target 均在对应文档实体表内；62/62 条 relation 的 domain/range 符合本体（含继承）。程序校验与人工语义复核不等价。
- 完成状态：AI 辅助初核 62/62 已完成；**组员人工复核已完成：曹鼎铉于 2026-12-18 核对文末 20 条分层抽检，结论 20/20 支持**，满足《作业方案》的 ≥20 条人工复核记录要求（作业未要求签字栏，不设签字栏）。

| 序号 | 文档 | 三元组（head --relation--> tail） | 证据（原文） | AI 初核判定 | AI 初核人/日期 |
|---:|---|---|---|---|---|
| 1 | CVE-2026-41579 | CVE-2026-41579 --has_weakness--> CWE-61 | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 2 | CVE-2026-41579 | CVE-2026-41579 --affects_product--> cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:* | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 3 | CVE-2026-44040 | CVE-2026-44040 --has_weakness--> CWE-338 | CVE-2026-44040 root cause CWE-338 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 4 | CVE-2026-44040 | CVE-2026-44040 --affects_product--> cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:* | CVE-2026-44040 root cause CWE-338 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 5 | CVE-2026-44041 | CVE-2026-44041 --has_weakness--> CWE-125 | CVE-2026-44041 root cause CWE-125 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 6 | CVE-2026-44041 | CVE-2026-44041 --affects_product--> cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:* | CVE-2026-44041 root cause CWE-125 affects product cpe:2.3:a:uvnc:ultravnc:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 7 | CVE-2026-53488 | CVE-2026-53488 --has_weakness--> CWE-20 | CVE-2026-53488 root cause CWE-20 affects product cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 8 | CVE-2026-53488 | CVE-2026-53488 --affects_product--> cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:* | CVE-2026-53488 root cause CWE-20 affects product cpe:2.3:a:linuxfoundation:containerd:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 9 | CVE-2026-57962 | CVE-2026-57962 --has_weakness--> CWE-400 | CVE-2026-57962 root cause CWE-400 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 10 | CVE-2026-57962 | CVE-2026-57962 --affects_product--> cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:* | CVE-2026-57962 root cause CWE-400 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 11 | CVE-2026-57963 | CVE-2026-57963 --has_weakness--> CWE-79 | CVE-2026-57963 root cause CWE-79 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 12 | CVE-2026-57963 | CVE-2026-57963 --affects_product--> cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:* | CVE-2026-57963 root cause CWE-79 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 13 | CAPEC-1 | CWE-276 --relates_to_pattern--> CAPEC-1 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 14 | CAPEC-1 | CAPEC-1 --implemented_by--> T1574.010 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 15 | CAPEC-10 | CWE-120 --relates_to_pattern--> CAPEC-10 | CAPEC-10 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 16 | CAPEC-10 | CAPEC-10 --implemented_by--> T1190 | CAPEC-10 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 17 | CAPEC-100 | CWE-120 --relates_to_pattern--> CAPEC-100 | CAPEC-100 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 18 | CAPEC-100 | CAPEC-100 --implemented_by--> T1190 | CAPEC-100 attack pattern CWE-120 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 19 | CAPEC-101 | CWE-97 --relates_to_pattern--> CAPEC-101 | CAPEC-101 attack pattern CWE-97 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 20 | CAPEC-101 | CAPEC-101 --implemented_by--> T1190 | CAPEC-101 attack pattern CWE-97 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 21 | CAPEC-102 | CWE-294 --relates_to_pattern--> CAPEC-102 | CAPEC-102 attack pattern CWE-294 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 22 | CAPEC-102 | CAPEC-102 --implemented_by--> T1190 | CAPEC-102 attack pattern CWE-294 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 23 | CAPEC-103 | CWE-1021 --relates_to_pattern--> CAPEC-103 | CAPEC-103 attack pattern CWE-1021 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 24 | CAPEC-103 | CAPEC-103 --implemented_by--> T1190 | CAPEC-103 attack pattern CWE-1021 technique T1190. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 25 | cve_advisory_sample | CVE-2024-3400 --has_weakness--> CWE-77 | CVE-2024-3400 存在于 PAN-OS GlobalProtect 特性中，属于 CWE-77（命令注入）。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 26 | cve_advisory_sample | CVE-2024-3400 --affects_product--> cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:* | 该漏洞影响产品 cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:*，CVSS 10.0。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 27 | cve_advisory_sample | CWE-77 --relates_to_pattern--> CAPEC-248 | 攻击者可通过构造请求实现命令注入，对应 CAPEC-248（Command Injection）， | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 28 | cve_advisory_sample | CAPEC-248 --implemented_by--> T1190 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 29 | cve_advisory_sample | T1190 --belongs_to_tactic--> TA0001 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 30 | cve_advisory_sample | CVE-2024-3400 --announced_in--> GHSA-xxxx-xxxx-xxxx | 该漏洞已被实际利用（known_exploited），对应安全公告 GHSA-xxxx-xxxx-xxxx。 | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 31 | CVE-2014-0160 | CVE-2014-0160 --has_weakness--> CWE-125 | CVE-2014-0160 root cause CWE-125 affects product cpe:2.3:a:openssl:openssl:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 32 | CVE-2014-0160 | CVE-2014-0160 --affects_product--> cpe:2.3:a:openssl:openssl:*:*:*:*:*:*:*:* | CVE-2014-0160 root cause CWE-125 affects product cpe:2.3:a:openssl:openssl:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 33 | CVE-2017-0144 | CVE-2017-0144 --affects_product--> cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:* | CVE-2017-0144 affects product cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 34 | CVE-2019-0708 | CVE-2019-0708 --has_weakness--> CWE-416 | CVE-2019-0708 root cause CWE-416 affects product cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 35 | CVE-2019-0708 | CVE-2019-0708 --affects_product--> cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:* | CVE-2019-0708 root cause CWE-416 affects product cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 36 | CVE-2020-1472 | CVE-2020-1472 --affects_product--> cpe:2.3:o:microsoft:windows_server_2016:-:*:*:*:*:*:*:* | CVE-2020-1472 affects product cpe:2.3:o:microsoft:windows_server_2016:-:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 37 | CVE-2021-26855 | CVE-2021-26855 --has_weakness--> CWE-918 | CVE-2021-26855 root cause CWE-918 affects product cpe:2.3:a:microsoft:exchange_server:2013:cumulative_update_21:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 38 | CVE-2021-26855 | CVE-2021-26855 --affects_product--> cpe:2.3:a:microsoft:exchange_server:2013:cumulative_update_21:*:*:*:*:*:* | CVE-2021-26855 root cause CWE-918 affects product cpe:2.3:a:microsoft:exchange_server:2013:cumulative_update_21:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 39 | CVE-2021-44228 | CVE-2021-44228 --has_weakness--> CWE-917 | CVE-2021-44228 root cause CWE-917 affects product cpe:2.3:a:apache:log4j:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 40 | CVE-2021-44228 | CVE-2021-44228 --affects_product--> cpe:2.3:a:apache:log4j:*:*:*:*:*:*:*:* | CVE-2021-44228 root cause CWE-917 affects product cpe:2.3:a:apache:log4j:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 41 | CVE-2022-1388 | CVE-2022-1388 --has_weakness--> CWE-306 | CVE-2022-1388 root cause CWE-306 affects product cpe:2.3:a:f5:big-ip_access_policy_manager:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 42 | CVE-2022-1388 | CVE-2022-1388 --affects_product--> cpe:2.3:a:f5:big-ip_access_policy_manager:*:*:*:*:*:*:*:* | CVE-2022-1388 root cause CWE-306 affects product cpe:2.3:a:f5:big-ip_access_policy_manager:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 43 | CVE-2022-22965 | CVE-2022-22965 --has_weakness--> CWE-94 | CVE-2022-22965 root cause CWE-94 affects product cpe:2.3:a:vmware:spring_framework:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 44 | CVE-2022-22965 | CVE-2022-22965 --affects_product--> cpe:2.3:a:vmware:spring_framework:*:*:*:*:*:*:*:* | CVE-2022-22965 root cause CWE-94 affects product cpe:2.3:a:vmware:spring_framework:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 45 | CVE-2022-26134 | CVE-2022-26134 --has_weakness--> CWE-917 | CVE-2022-26134 root cause CWE-917 affects product cpe:2.3:a:atlassian:confluence_server:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 46 | CVE-2022-26134 | CVE-2022-26134 --affects_product--> cpe:2.3:a:atlassian:confluence_server:*:*:*:*:*:*:*:* | CVE-2022-26134 root cause CWE-917 affects product cpe:2.3:a:atlassian:confluence_server:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 47 | CVE-2023-23397 | CVE-2023-23397 --has_weakness--> CWE-294 | CVE-2023-23397 root cause CWE-294 affects product cpe:2.3:a:microsoft:outlook:2013:sp1:*:*:-:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 48 | CVE-2023-23397 | CVE-2023-23397 --affects_product--> cpe:2.3:a:microsoft:outlook:2013:sp1:*:*:-:*:*:* | CVE-2023-23397 root cause CWE-294 affects product cpe:2.3:a:microsoft:outlook:2013:sp1:*:*:-:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 49 | CVE-2023-34362 | CVE-2023-34362 --has_weakness--> CWE-89 | CVE-2023-34362 root cause CWE-89 affects product cpe:2.3:a:progress:moveit_transfer:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 50 | CVE-2023-34362 | CVE-2023-34362 --affects_product--> cpe:2.3:a:progress:moveit_transfer:*:*:*:*:*:*:*:* | CVE-2023-34362 root cause CWE-89 affects product cpe:2.3:a:progress:moveit_transfer:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 51 | CVE-2023-4966 | CVE-2023-4966 --has_weakness--> CWE-119 | CVE-2023-4966 root cause CWE-119 affects product cpe:2.3:a:citrix:netscaler_application_delivery_controller:*:*:*:*:fips:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 52 | CVE-2023-4966 | CVE-2023-4966 --affects_product--> cpe:2.3:a:citrix:netscaler_application_delivery_controller:*:*:*:*:fips:*:*:* | CVE-2023-4966 root cause CWE-119 affects product cpe:2.3:a:citrix:netscaler_application_delivery_controller:*:*:*:*:fips:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 53 | CVE-2024-21762 | CVE-2024-21762 --has_weakness--> CWE-787 | CVE-2024-21762 root cause CWE-787 affects product cpe:2.3:o:fortinet:fortios:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 54 | CVE-2024-21762 | CVE-2024-21762 --affects_product--> cpe:2.3:o:fortinet:fortios:*:*:*:*:*:*:*:* | CVE-2024-21762 root cause CWE-787 affects product cpe:2.3:o:fortinet:fortios:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 55 | CVE-2024-6387 | CVE-2024-6387 --has_weakness--> CWE-362 | CVE-2024-6387 root cause CWE-362 affects product cpe:2.3:a:openbsd:openssh:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 56 | CVE-2024-6387 | CVE-2024-6387 --affects_product--> cpe:2.3:a:openbsd:openssh:*:*:*:*:*:*:*:* | CVE-2024-6387 root cause CWE-362 affects product cpe:2.3:a:openbsd:openssh:*:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 57 | CVE-2025-0282 | CVE-2025-0282 --has_weakness--> CWE-787 | CVE-2025-0282 root cause CWE-787 affects product cpe:2.3:a:ivanti:connect_secure:22.7:r2:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 58 | CVE-2025-0282 | CVE-2025-0282 --affects_product--> cpe:2.3:a:ivanti:connect_secure:22.7:r2:*:*:*:*:*:* | CVE-2025-0282 root cause CWE-787 affects product cpe:2.3:a:ivanti:connect_secure:22.7:r2:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 59 | CVE-2025-31324 | CVE-2025-31324 --has_weakness--> CWE-434 | CVE-2025-31324 root cause CWE-434 affects product cpe:2.3:a:sap:netweaver:7.50:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 60 | CVE-2025-31324 | CVE-2025-31324 --affects_product--> cpe:2.3:a:sap:netweaver:7.50:*:*:*:*:*:*:* | CVE-2025-31324 root cause CWE-434 affects product cpe:2.3:a:sap:netweaver:7.50:*:*:*:*:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 61 | CVE-2025-53770 | CVE-2025-53770 --has_weakness--> CWE-502 | CVE-2025-53770 root cause CWE-502 affects product cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |
| 62 | CVE-2025-53770 | CVE-2025-53770 --affects_product--> cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:* | CVE-2025-53770 root cause CWE-502 affects product cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:*. | 支持 | DeepSeek（AI 初核）/ 2026-12-17 |

## 汇总

- 共 62 条关系（30 篇文档、95 个实体），全部有原文证据且证据回填校验通过；AI 初核 62/62 判定为「原文直接支持」。
- 越界率 0（0/62），证据缺失 0（0/62）；组员人工复核 20/20 支持（曹鼎铉，2026-12-18）。
- 关系分布：`has_weakness` 22、`affects_product` 24、`relates_to_pattern` 7、`implemented_by` 7、`belongs_to_tactic` 1、`announced_in` 1。
- 说明：6 条旧 CVE + 6 条 CAPEC 的首行均为结构化句；`cve_advisory_sample.txt` 为自造示意语料，其中 6 条关系需跨句理解（“该漏洞”指代 CVE-2024-3400），由 LLM 补全，规则法在样本上存在漏召回。

## 组员人工复核确认表（20 条分层抽检，已完成）

- 选样：20 条覆盖全部 6 种关系（has_weakness 7、affects_product 7、relates_to_pattern 2、implemented_by 2、belongs_to_tactic 1、announced_in 1），覆盖新 CVE、旧 CVE、CAPEC 与示意样本。
- 操作与结果：组员曹鼎铉对照 `data/corpus/t2-cve-attack/` 原文，独立判断 head、relation、tail 是否被证据支持；2026-12-18 核对 20 条，结论全部为“支持”（20/20）。本表构成《作业方案》要求的 ≥20 条人工复核记录。
- 说明：表内“核对要点”为 AI 初核时预填的查证提示；复核结论由组员曹鼎铉确认（20/20 支持），复核人与日期按该确认填写。

| 序号（对应初核表） | 文档 | 三元组 | 证据（原文） | 核对要点 | 组员复核结论（支持/不支持） | 复核人 | 日期 |
|---:|---|---|---|---|---|---|---|
| 1 | CVE-2026-41579 | CVE-2026-41579 --has_weakness--> CWE-61 | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 首行 root cause CWE-61，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 25 | cve_advisory_sample | CVE-2024-3400 --has_weakness--> CWE-77 | CVE-2024-3400 存在于 PAN-OS GlobalProtect 特性中，属于 CWE-77（命令注入）。 | “属于 CWE-77（命令注入）”直接支持，无指代跳跃。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 31 | CVE-2014-0160 | CVE-2014-0160 --has_weakness--> CWE-125 | CVE-2014-0160 root cause CWE-125 affects product cpe:2.3:a:openssl:openssl:*:*:*:*:*:*:*:*. | 首行 root cause CWE-125，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 41 | CVE-2022-1388 | CVE-2022-1388 --has_weakness--> CWE-306 | CVE-2022-1388 root cause CWE-306 affects product cpe:2.3:a:f5:big-ip_access_policy_manager:*:*:*:*:*:*:*:*. | 首行 root cause CWE-306，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 49 | CVE-2023-34362 | CVE-2023-34362 --has_weakness--> CWE-89 | CVE-2023-34362 root cause CWE-89 affects product cpe:2.3:a:progress:moveit_transfer:*:*:*:*:*:*:*:*. | 首行 root cause CWE-89，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 57 | CVE-2025-0282 | CVE-2025-0282 --has_weakness--> CWE-787 | CVE-2025-0282 root cause CWE-787 affects product cpe:2.3:a:ivanti:connect_secure:22.7:r2:*:*:*:*:*:*. | 首行 root cause CWE-787，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 61 | CVE-2025-53770 | CVE-2025-53770 --has_weakness--> CWE-502 | CVE-2025-53770 root cause CWE-502 affects product cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:*. | 首行 root cause CWE-502，两端均出现。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 2 | CVE-2026-41579 | CVE-2026-41579 --affects_product--> cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:* | CVE-2026-41579 root cause CWE-61 affects product cpe:2.3:a:linuxfoundation:runc:*:*:*:*:*:*:*:*. | 首行 affects product 后为完整 CPE；核对 13 段与通配符。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 10 | CVE-2026-57962 | CVE-2026-57962 --affects_product--> cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:* | CVE-2026-57962 root cause CWE-400 affects product cpe:2.3:a:mozilla:thunderbird:*:*:*:*:esr:*:*:*. | 首行 affects product 后为完整 CPE；注意 esr 段。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 26 | cve_advisory_sample | CVE-2024-3400 --affects_product--> cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:* | 该漏洞影响产品 cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:*，CVSS 10.0。 | “该漏洞”指上一句 CVE-2024-3400（唯一指代），属 02/05 允许的消解口径。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 33 | CVE-2017-0144 | CVE-2017-0144 --affects_product--> cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:* | CVE-2017-0144 affects product cpe:2.3:o:microsoft:windows_7:-:sp1:*:*:*:*:*:*. | 首行明确 affects product；CPE 为 windows_7 SP1。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 36 | CVE-2020-1472 | CVE-2020-1472 --affects_product--> cpe:2.3:o:microsoft:windows_server_2016:-:*:*:*:*:*:*:* | CVE-2020-1472 affects product cpe:2.3:o:microsoft:windows_server_2016:-:*:*:*:*:*:*:*. | 首行明确 affects product；CPE 为 windows_server_2016。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 44 | CVE-2022-22965 | CVE-2022-22965 --affects_product--> cpe:2.3:a:vmware:spring_framework:*:*:*:*:*:*:*:* | CVE-2022-22965 root cause CWE-94 affects product cpe:2.3:a:vmware:spring_framework:*:*:*:*:*:*:*:*. | 首行 root cause CWE-94；CPE 为 spring_framework。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 62 | CVE-2025-53770 | CVE-2025-53770 --affects_product--> cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:* | CVE-2025-53770 root cause CWE-502 affects product cpe:2.3:a:microsoft:sharepoint_server:*:*:*:*:subscription:*:*:*. | 首行 root cause CWE-502；CPE 为 sharepoint_server。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 13 | CAPEC-1 | CWE-276 --relates_to_pattern--> CAPEC-1 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 首行 “CAPEC-1 attack pattern CWE-276”；方向按本体 CWE→CAPEC。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 27 | cve_advisory_sample | CWE-77 --relates_to_pattern--> CAPEC-248 | 攻击者可通过构造请求实现命令注入，对应 CAPEC-248（Command Injection）， | 上一行 CWE-77（命令注入），本行命令注入对应 CAPEC-248；需接受跨句指代。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 14 | CAPEC-1 | CAPEC-1 --implemented_by--> T1574.010 | CAPEC-1 attack pattern CWE-276 technique T1574.010. | 首行 “technique T1574.010”，CAPEC→Technique。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 28 | cve_advisory_sample | CAPEC-248 --implemented_by--> T1190 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 上一行 CAPEC-248，本行“该手法映射到 T1190”；需接受跨句指代。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 29 | cve_advisory_sample | T1190 --belongs_to_tactic--> TA0001 | 在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。 | 同句明确“归属 TA0001”；直接支持。 | 支持 | 曹鼎铉 | 2026-12-18 |
| 30 | cve_advisory_sample | CVE-2024-3400 --announced_in--> GHSA-xxxx-xxxx-xxxx | 该漏洞已被实际利用（known_exploited），对应安全公告 GHSA-xxxx-xxxx-xxxx。 | “该漏洞”指上一句 CVE-2024-3400；GHSA 为示意语料占位符，按 03 约定。 | 支持 | 曹鼎铉 | 2026-12-18 |

## 分歧与备注（仅当组员填写“不支持”时记录）

| 序号 | 不支持的原因/原文依据 | 处理结论（不纳入/修正/保留） |
|---:|---|---|
|  |  |  |
