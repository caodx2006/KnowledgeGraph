#!/usr/bin/env python3
"""生成 7 个选题的目录骨架：topic.yaml / ontology.json / patterns.yaml / lexicons.yaml
/ aliases.yaml / fixtures/（离线示意语料）/ README.md

用法：python tools/gen_topics.py [--force]

设计说明：本体种子（ontology.json）是本作业真正的"领域智力投入"，放在这里集中维护
便于教师审阅与迭代；生成出来的 topics/<id>/ 是学生直接改的文件（学生可自由扩展类/关系，
但需同步更新本体与规则）。
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def C(cid, label, definition="", parent=None, source=""):
    return {"id": cid, "label": label, "definition": definition, "parent": parent, "source": source}


def R(rid, label, definition="", domain=None, rng=None, parent=None,
      symmetric=False, transitive=False):
    d = {"id": rid, "label": label, "definition": definition, "domain": domain,
         "range": rng, "parent": parent}
    if symmetric:
        d["symmetric"] = True
    if transitive:
        d["transitive"] = True
    return d


def A(aid, label, domain=None, rng="xsd:string"):
    return {"id": aid, "label": label, "domain": domain, "range": rng}


TOPICS: dict[str, dict] = {}


# --------------------------------------------------------------------------- #
# T1 网络资产与拓扑
# --------------------------------------------------------------------------- #
TOPICS["t1-net-assets"] = {
    "title": "网络设备、接口与链路资产知识图谱",
    "description": "把设备/接口/链路/IP 段/厂商/角色串成资产拓扑图，支撑影响面分析与故障定位问答。",
    "namespace": "http://kgcourse.org/ontology/net-assets#",
    "version": "v1.0",
    "source_url": "https://github.com/netbox-community/netbox",
    "classes": [
        C("Asset", "网络资产", "所有可管理网络对象的总类"),
        C("Device", "网络设备", "交换机/路由器/防火墙/负载均衡等", "Asset"),
        C("Interface", "接口", "设备的物理或逻辑接口", "Asset"),
        C("Link", "链路", "两个接口之间的物理或逻辑连接", "Asset"),
        C("IPSubnet", "IP 网段", "CIDR 表示的地址段", "Asset"),
        C("IPAddress", "IP 地址", "单个地址及其掩码/VRF", "Asset"),
        C("VLAN", "VLAN", "二层广播域标识", "Asset"),
        C("DeviceRole", "设备角色", "核心/汇聚/接入/边界等", "Asset"),
        C("Site", "站点/机房", "物理位置", "Asset"),
        C("Vendor", "厂商", "设备或软件供应商", "Asset"),
        C("Service", "承载服务", "运行在设备上的网络服务", "Asset"),
        C("Incident", "故障事件", "一次可观测的故障工单/告警", "Asset"),
    ],
    "relations": [
        R("has_interface", "具有接口", "设备物理包含接口", "Device", "Interface"),
        R("connects_to", "连接到", "接口之间的链路关系（对称）", "Interface", "Interface", symmetric=True),
        R("has_subnet", "配置网段", "接口上配置的 IP 网段", "Interface", "IPSubnet"),
        R("has_role", "角色为", "设备在拓扑中的角色", "Device", "DeviceRole"),
        R("located_at", "位于", "设备所在站点", "Device", "Site"),
        R("made_by", "厂商为", "设备制造/系统供应商", "Device", "Vendor"),
        R("runs", "运行", "设备上运行的网络服务", "Device", "Service"),
        R("belongs_to", "属于", "接口/VLAN 归属设备或站点", "Interface", "Device"),
        R("serves", "服务于", "设备服务的业务网段", "Device", "IPSubnet"),
        R("affected_by", "受影响于", "资产受故障事件影响", "Asset", "Incident"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("hostname", "主机名", "Device"), A("mgmt_ip", "管理地址", "Device"),
                   A("if_name", "接口名", "Interface"), A("speed_mbps", "速率", "Interface"),
                   A("cidr", "CIDR", "IPSubnet"), A("role_name", "角色名", "DeviceRole")],
    "fusion": {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.2}},
    "fixture": "fixtures/campus_network.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "Device", "regex": r"(?m)^\s*hostname\s+([\w.-]+)", "id_template": "dev:{1}",
             "label_template": "{1}"},
            {"type": "Device", "regex": r"\b(SW|RT|FW|LB)[-_]?([A-Z0-9]{2,})[-_]([A-Z0-9]+)\b",
             "id_template": "dev:{1}-{2}-{3}", "label_template": "{1}-{2}-{3}"},
            {"type": "Interface", "regex": r"\b((?:Gi|Te|Fa|Eth|GE|XGE|Vlanif|Loopback)[\w./:-]*\d)\b",
             "id_template": "if:{doc}:{1}", "label_template": "{1}", "flags": ["IGNORECASE"]},
            {"type": "IPSubnet", "regex": r"\b((?:\d{1,3}\.){3}\d{1,3}/\d{1,2})\b",
             "id_template": "net:{1}", "label_template": "{1}"},
            {"type": "IPAddress", "regex": r"\b((?:\d{1,3}\.){3}\d{1,3})(?![/\d])",
             "id_template": "ip:{1}", "label_template": "{1}"},
            {"type": "VLAN", "regex": r"(?i)\bvlan\s*(\d{1,4})\b", "id_template": "vlan:{1}",
             "label_template": "VLAN {1}"},
            {"type": "Incident", "regex": r"(?i)\b(INC[-_]?\d{3,8})\b", "id_template": "inc:{1}",
             "label_template": "{1}"},
        ],
        "relations": [
            {"name": "connects_to", "relation": "connects_to", "source_type": "Interface",
             "target_type": "Interface", "trigger": r"(?i)\bconnect|uplink|链路|对接|互联|直连\b"},
            {"name": "affected_by", "relation": "affected_by", "source_type": "Device",
             "target_type": "Incident", "trigger": r"(?i)\b(impact|outage|故障|中断|受影响|告警)\b"},
            {"name": "has_subnet", "relation": "has_subnet", "source_type": "Interface",
             "target_type": "IPSubnet", "trigger": r"(?i)\b(ip address|gateway|网段|地址)\b"},
            {"name": "runs", "relation": "runs", "source_type": "Device", "target_type": "Service",
             "trigger": r"(?i)\b(running|running-config|启用|服务)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "DeviceRole": ["core switch", "aggregation switch", "access switch", "border router",
                       "核心交换机", "汇聚交换机", "接入交换机", "出口路由器", "防火墙"],
        "Vendor": ["Cisco", "Huawei", "H3C", "Juniper", "Arista", "Ruijie", "锐捷", "华为", "思科"],
        "Service": ["DHCP", "NTP", "SNMP", "Syslog", "SSH", "RADIUS", "DNS relay", "OSPF", "BGP"],
        "Site": ["主数据中心", "同城灾备", "校区", "教学楼", "图书馆", "实验楼"],
    },
    "gold": [
        {"type": "Device", "label": "CORE-SW-01", "doc": "campus_network"},
        {"type": "Device", "label": "ACC-SW-12", "doc": "campus_network"},
        {"type": "Interface", "label": "Gi0/1", "doc": "campus_network"},
        {"type": "IPSubnet", "label": "10.10.20.0/24", "doc": "campus_network"},
        {"head": "CORE-SW-01", "head_type": "Device", "relation": "connects_to",
         "tail": "ACC-SW-12", "tail_type": "Device", "doc": "campus_network"},
        {"head": "ACC-SW-12", "head_type": "Device", "relation": "has_subnet",
         "tail": "10.10.20.0/24", "tail_type": "IPSubnet", "doc": "campus_network"},
    ],
}

# --------------------------------------------------------------------------- #
# T2 安全威胁情报（CVE / CWE / CPE / ATT&CK）
# --------------------------------------------------------------------------- #
TOPICS["t2-cve-attack"] = {
    "title": "网络安全威胁情报知识图谱（CVE × CWE × CPE × ATT&CK）",
    "description": "跨源打通漏洞、弱点、受影响产品与攻击技术，支撑「某型号设备当前暴露面」与检测覆盖分析。",
    "namespace": "http://kgcourse.org/ontology/threat-intel#",
    "version": "v1.0",
    "source_url": "https://attack.mitre.org/",
    "classes": [
        C("SecurityConcept", "安全概念", "安全域顶层概念"),
        C("Vulnerability", "漏洞", "CVE 实例", "SecurityConcept"),
        C("Weakness", "弱点类型", "CWE 根因分类", "SecurityConcept"),
        C("AttackPattern", "攻击模式", "CAPEC 手法", "SecurityConcept"),
        C("Product", "产品/平台", "CPE 标识的软硬件", "SecurityConcept"),
        C("Technique", "攻击技术", "ATT&CK Technique（Txxxx）", "SecurityConcept"),
        C("Tactic", "战术", "ATT&CK Tactic（TAxxxx）", "SecurityConcept"),
        C("Group", "攻击组织", "ATT&CK Group", "SecurityConcept"),
        C("Malware", "恶意软件", "ATT&CK Software", "SecurityConcept"),
        C("Mitigation", "缓解措施", "ATT&CK Mitigation / 补丁", "SecurityConcept"),
        C("DetectionRule", "检测规则", "Sigma / Nuclei / YARA 规则", "SecurityConcept"),
        C("Exploit", "利用代码", "ExploitDB / PoC", "SecurityConcept"),
        C("Advisory", "安全公告", "GHSA / OSV / 厂商公告", "SecurityConcept"),
    ],
    "relations": [
        R("has_weakness", "根因是", "漏洞的 CWE 分类", "Vulnerability", "Weakness"),
        R("affects_product", "影响产品", "漏洞影响的 CPE 产品", "Vulnerability", "Product"),
        R("has_cvss", "危害评分", "CVSS/EPSS 富化信息（属性形式亦可）", "Vulnerability", "Vulnerability"),
        R("exploited_by", "被利用", "存在公开利用代码", "Vulnerability", "Exploit"),
        R("known_exploited", "已被实际利用", "进入 KEV 目录", "Vulnerability", "Vulnerability"),
        R("announced_in", "公告于", "对应的安全公告", "Vulnerability", "Advisory"),
        R("relates_to_pattern", "手法对应", "CWE → CAPEC", "Weakness", "AttackPattern"),
        R("implemented_by", "技术上实现", "攻击模式 → ATT&CK 技术", "AttackPattern", "Technique"),
        R("belongs_to_tactic", "归属战术", "技术 → 战术", "Technique", "Tactic"),
        R("used_by", "被使用", "组织/恶意软件 → 技术", "Group", "Technique"),
        R("detects", "检测", "检测规则 → 技术", "DetectionRule", "Technique"),
        R("mitigates", "缓解", "缓解措施 → 技术", "Mitigation", "Technique"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("cve_id", "CVE 编号", "Vulnerability"), A("cwe_id", "CWE 编号", "Weakness"),
                   A("cvss_score", "CVSS 分值", "Vulnerability", "xsd:decimal"),
                   A("epss", "EPSS 概率", "Vulnerability", "xsd:decimal"),
                   A("tech_id", "技术编号", "Technique"), A("cpe_uri", "CPE", "Product")],
    "fusion": {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.3}},
    "fixture": "fixtures/cve_advisory_sample.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "Vulnerability", "regex": r"\b(CVE-\d{4}-\d{4,7})\b", "id_template": "cve:{1}",
             "label_template": "{1}"},
            {"type": "Weakness", "regex": r"\b(CWE-\d{1,4})\b", "id_template": "cwe:{1}",
             "label_template": "{1}"},
            {"type": "AttackPattern", "regex": r"\b(CAPEC-\d{1,4})\b", "id_template": "capec:{1}",
             "label_template": "{1}"},
            {"type": "Technique", "regex": r"\b(T1\d{3}(?:\.\d{3})?)\b", "id_template": "attck:{1}",
             "label_template": "{1}"},
            {"type": "Tactic", "regex": r"\b(TA\d{4})\b", "id_template": "tactic:{1}",
             "label_template": "{1}"},
            {"type": "Advisory", "regex": r"\b(GHSA-[\w-]{8,})\b", "id_template": "ghsa:{1}",
             "label_template": "{1}"},
            {"type": "Product", "regex": r"\b(cpe:2\.3:[aho]:[\w.:~*-]+)", "id_template": "cpe:{1}",
             "label_template": "{1}"},
            {"type": "DetectionRule", "regex": r"(?i)\b(sigma|nuclei|yara)\b[\s:：]*([\w.-]{3,40})",
             "id_template": "det:{1}:{2}", "label_template": "{1} {2}"},
        ],
        "relations": [
            {"name": "has_weakness", "relation": "has_weakness", "source_type": "Vulnerability",
             "target_type": "Weakness", "trigger": r"(?i)\b(cwe|root cause|根因|属于)\b"},
            {"name": "relates_to_pattern", "relation": "relates_to_pattern", "source_type": "Weakness",
             "target_type": "AttackPattern", "trigger": r"(?i)\b(capec|attack pattern|攻击模式)\b"},
            {"name": "detects", "relation": "detects", "source_type": "DetectionRule",
             "target_type": "Technique", "trigger": r"(?i)\b(detect|检测|coverage|覆盖)\b"},
            {"name": "affects_product", "relation": "affects_product", "source_type": "Vulnerability",
             "target_type": "Product", "trigger": r"(?i)\b(affect|vulnerable|影响|受影|运行)\b"},
            {"name": "announced_in", "relation": "announced_in", "source_type": "Vulnerability",
             "target_type": "Advisory", "trigger": r"(?i)\b(advisory|ghsa|公告)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "Tactic": ["Initial Access", "Execution", "Persistence", "Privilege Escalation",
                   "Defense Evasion", "Credential Access", "Discovery", "Lateral Movement",
                   "Collection", "Command and Control", "Exfiltration", "Impact"],
        "Mitigation": ["network segmentation", "patch management", "MFA", "least privilege",
                       "网络分段", "补丁管理", "最小权限"],
    },
    "gold": [
        {"type": "Vulnerability", "label": "CVE-2024-3400", "doc": "cve_advisory_sample"},
        {"type": "Weakness", "label": "CWE-77", "doc": "cve_advisory_sample"},
        {"type": "Technique", "label": "T1190", "doc": "cve_advisory_sample"},
        {"head": "CVE-2024-3400", "head_type": "Vulnerability", "relation": "has_weakness",
         "tail": "CWE-77", "tail_type": "Weakness", "doc": "cve_advisory_sample"},
        {"head": "CWE-77", "head_type": "Weakness", "relation": "relates_to_pattern",
         "tail": "CAPEC-248", "tail_type": "AttackPattern", "doc": "cve_advisory_sample"},
    ],
}

# --------------------------------------------------------------------------- #
# T3 日志与故障根因
# --------------------------------------------------------------------------- #
TOPICS["t3-log-rca"] = {
    "title": "网络与系统日志驱动的故障根因知识图谱",
    "description": "把日志模板、事件、组件与故障根因连成因果图，支持「日志 → 异常 → 根因」链式推理。",
    "namespace": "http://kgcourse.org/ontology/log-rca#",
    "version": "v1.0",
    "source_url": "https://github.com/logpai/loghub",
    "classes": [
        C("LogEntity", "日志域对象", "日志域顶层概念"),
        C("LogTemplate", "日志模板", "日志解析后的事件模板（含通配符）", "LogEntity"),
        C("LogEvent", "日志事件", "一条具体日志", "LogEntity"),
        C("Host", "主机/设备", "产生日志的节点", "LogEntity"),
        C("Service", "服务/进程", "日志所属组件", "LogEntity"),
        C("Anomaly", "异常", "检测到的异常序列/指标偏移", "LogEntity"),
        C("Fault", "故障", "一次故障事件", "LogEntity"),
        C("RootCause", "根因", "故障根因类别", "LogEntity"),
        C("Metric", "指标", "CPU/内存/丢包率/时延等", "LogEntity"),
        C("Action", "处置动作", "回滚/重启/扩容/切流等", "LogEntity"),
    ],
    "relations": [
        R("has_template", "模板为", "日志事件对应的模板", "LogEvent", "LogTemplate"),
        R("produced_by", "产生于", "日志来自哪个组件", "LogEvent", "Service"),
        R("runs_on", "运行于", "服务所在主机", "Service", "Host"),
        R("precedes", "先于", "事件序列先后关系", "LogEvent", "LogEvent"),
        R("indicates", "指示", "日志模板指示异常", "LogTemplate", "Anomaly"),
        R("causes", "导致", "根因/异常导致故障", "Anomaly", "Fault"),
        R("root_cause_of", "根因为", "根因类别 → 故障", "RootCause", "Fault"),
        R("mitigated_by", "处置方式", "故障的处置动作", "Fault", "Action"),
        R("correlates_with", "相关", "指标与异常相关", "Metric", "Anomaly"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("template_id", "模板 ID", "LogTemplate"),
                   A("raw_line", "原始行", "LogEvent"),
                   A("timestamp", "时间戳", "LogEvent"),
                   A("severity", "级别", "LogEvent")],
    "fusion": {"weights": {"rule": 1.0, "model": 1.0, "llm": 1.1}},
    "fixture": "fixtures/network_device_log_sample.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "Host", "regex": r"(?m)^\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\s+(\S+)",
             "id_template": "host:{1}", "label_template": "{1}"},
            {"type": "Anomaly", "regex": r"(?i)\b(BGP peer down|link flapped|packet loss|"
                                              r"CRC error|interface down|端口震荡|丢包)\b",
             "id_template": "anom:{1}", "label_template": "{1}"},
            {"type": "Fault", "regex": r"(?i)\b(outage|traffic drop|blackhole|业务中断|流中断)\b",
             "id_template": "fault:{1}", "label_template": "{1}"},
            {"type": "Action", "regex": r"(?i)\b(restart|reload|failover|rollback|switchover|"
                                         r"重启|切换|回滚)\b",
             "id_template": "act:{1}", "label_template": "{1}"},
        ],
        "relations": [
            {"name": "indicates", "relation": "indicates", "source_type": "Anomaly",
             "target_type": "Fault", "trigger": r"(?i)\b(caused|due to|导致|引发|造成)\b"},
            {"name": "correlates_with", "relation": "correlates_with", "source_type": "Anomaly",
             "target_type": "Action", "trigger": r"(?i)\b(after|following|随后|处置后)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "Metric": ["CPU utilization", "memory usage", "packet loss", "latency", "jitter",
                   "bandwidth", "CRC errors", "CPU 利用率", "内存占用", "丢包率", "时延", "抖动"],
        "RootCause": ["hardware failure", "software bug", "configuration error", "power outage",
                      "fiber cut", "硬件故障", "软件缺陷", "配置错误", "断电", "光纤中断"],
        "Service": ["bgpd", "ospfd", "snmpd", "syslog-ng", "kubelet", "dockerd", "nginx", "idms"],
        "Host": ["core-sw-01", "agg-sw-03", "edge-rt-02", "acc-sw-12", "node-17", "node-42"],
    },
    "gold": [
        {"type": "Anomaly", "label": "BGP peer down", "doc": "network_device_log_sample"},
        {"type": "RootCause", "label": "fiber cut", "doc": "network_device_log_sample"},
        {"head": "BGP peer down", "head_type": "Anomaly", "relation": "indicates",
         "tail": "packet loss", "tail_type": "Metric", "doc": "network_device_log_sample"},
    ],
}

# --------------------------------------------------------------------------- #
# T4 BGP 路由安全
# --------------------------------------------------------------------------- #
TOPICS["t4-bgp-routing"] = {
    "title": "BGP 路由事件与 AS 关系知识图谱",
    "description": "以 AS/前缀/AS_PATH 为主干，构建路由事件图，支撑劫持/泄露事件的路径一致性检查。",
    "namespace": "http://kgcourse.org/ontology/bgp#",
    "version": "v1.0",
    "source_url": "https://bgpstream.caida.org/",
    "classes": [
        C("RouteObject", "路由对象", "路由域顶层概念"),
        C("AS", "自治系统", "AS 号", "RouteObject"),
        C("Organization", "机构", "AS 的注册所有者", "RouteObject"),
        C("Prefix", "IP 前缀", "被通告的地址段", "RouteObject"),
        C("ASPath", "AS 路径", "路由通告中的路径序列", "RouteObject"),
        C("Announcement", "路由通告", "一次 update 消息中的宣告", "RouteObject"),
        C("Withdrawal", "路由撤销", "一次 update 消息中的撤销", "RouteObject"),
        C("ROA", "ROA 授权", "RPKI 中的签发对象", "RouteObject"),
        C("HijackEvent", "劫持/泄露事件", "被检测出的异常路由事件", "RouteObject"),
        C("Collector", "采集点", "RouteViews/RIS 采集器", "RouteObject"),
    ],
    "relations": [
        R("originates", "始发", "AS 始发某前缀", "AS", "Prefix"),
        R("announced_by", "通告方", "通告由某采集点/AS 观测到", "Announcement", "Collector"),
        R("has_path", "路径为", "通告的 AS_PATH", "Announcement", "ASPath"),
        R("path_contains", "路径包含", "AS_PATH 中的 AS 序列", "ASPath", "AS"),
        R("had_prefix", "涉及前缀", "通告涉及的前缀", "Announcement", "Prefix"),
        R("owned_by", "归属机构", "AS 的注册机构", "AS", "Organization"),
        R("authorized_by", "被授权", "前缀被 ROA 授权给 AS", "Prefix", "ROA"),
        R("involves_as", "涉及 AS", "事件涉及的 AS", "HijackEvent", "AS"),
        R("involves_prefix", "涉及前缀", "事件涉及的前缀", "HijackEvent", "Prefix"),
        R("detected_at", "检测时间", "事件的采集时间（属性形式亦可）", "HijackEvent", "Collector"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("asn", "AS 号", "AS"), A("prefix_cidr", "前缀", "Prefix"),
                   A("path_string", "AS_PATH 字符串", "ASPath"),
                   A("as_rel", "商业关系", "AS", "xsd:string")],
    "fusion": {"weights": {"rule": 1.2, "model": 0.8, "llm": 1.0}},
    "fixture": "fixtures/bgp_update_sample.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "AS", "regex": r"(?i)\bAS(\d{1,10})\b", "id_template": "as:{1}",
             "label_template": "AS{1}"},
            {"type": "Prefix", "regex": r"\b((?:\d{1,3}\.){3}\d{1,3}/\d{1,2})\b",
             "id_template": "prefix:{1}", "label_template": "{1}"},
            {"type": "ASPath", "regex": r"\b(\d{2,10}(?:\s+\d{2,10}){1,12})\b",
             "id_template": "path:{doc}:{n}", "label_template": "{1}"},
            {"type": "HijackEvent", "regex": r"(?i)\b(hijack|route leak|prefix leak|劫持|路由泄露)\b",
             "id_template": "evt:{doc}:{n}", "label_template": "{1}"},
            {"type": "Collector", "regex": r"\b(route-views[\w.-]*|rrc\d{2})\b",
             "id_template": "collector:{1}", "label_template": "{1}"},
        ],
        "relations": [
            {"name": "originates", "relation": "originates", "source_type": "AS",
             "target_type": "Prefix", "trigger": r"(?i)\b(originat|originate|始发|宣告)\b"},
            {"name": "involves_as", "relation": "involves_as", "source_type": "HijackEvent",
             "target_type": "AS", "trigger": r"(?i)\b(hijack|leak|劫持|泄露)\b"},
            {"name": "involves_prefix", "relation": "involves_prefix", "source_type": "HijackEvent",
             "target_type": "Prefix", "trigger": r"(?i)\b(hijack|leak|劫持|泄露)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "HijackEvent": ["BGP hijack", "route leak", "prefix hijack", "MOAS conflict",
                        "路由劫持", "路由泄露", "多源始发"],
        "Collector": ["route-views2", "route-views6", "rrc00", "rrc01", "rrc24"],
    },
    "gold": [
        {"type": "AS", "label": "AS12345", "doc": "bgp_update_sample"},
        {"type": "Prefix", "label": "203.0.113.0/24", "doc": "bgp_update_sample"},
        {"head": "AS12345", "head_type": "AS", "relation": "originates",
         "tail": "203.0.113.0/24", "tail_type": "Prefix", "doc": "bgp_update_sample"},
    ],
}

# --------------------------------------------------------------------------- #
# T5 TCP/IP 协议与 RFC 规范（完整 demo）
# --------------------------------------------------------------------------- #
TOPICS["t5-protocol-rfc"] = {
    "title": "TCP/IP 协议栈与 RFC 规范知识图谱",
    "description": "把 RFC 文档结构（章节/引用/废弃关系）、协议、协议分层、规范关键字（RFC 2119）"
                   "与报文域连成规范图谱，支撑「协议行为可溯源」的问答与配置核查。",
    "namespace": "http://kgcourse.org/ontology/protocol#",
    "version": "v1.0",
    "source_url": "https://www.rfc-editor.org/",
    "classes": [
        C("SpecObject", "规范对象", "规范域顶层概念"),
        C("Document", "规范文档", "RFC/BCP/STD 等文档", "SpecObject"),
        C("RFC", "RFC 文档", "征求意见稿", "Document"),
        C("Section", "章节", "RFC 内的章节", "SpecObject"),
        C("Protocol", "协议", "TCP/UDP/IP 等", "SpecObject"),
        C("Layer", "协议分层", "应用层/传输层/网络层/链路层", "SpecObject"),
        C("MessageField", "报文域", "首部字段", "SpecObject"),
        C("NormativeKeyword", "规范性关键字", "RFC 2119 定义的关键字", "SpecObject"),
        C("Obligation", "规范性要求", "一条带关键字的规范要求", "SpecObject"),
        C("Port", "端口号", "传输层端口", "SpecObject"),
        C("Extension", "扩展项", "首部选项/扩展首部", "SpecObject"),
    ],
    "relations": [
        R("defined_in", "定义于", "协议/概念被哪个文档定义", "Protocol", "Document"),
        R("specifies", "规范", "文档规范了某协议", "RFC", "Protocol"),
        R("contains", "包含章节", "文档包含章节", "Document", "Section"),
        R("cites", "引用了", "文档引用其他文档", "Document", "Document"),
        R("obsoletes", "废弃", "新版废弃旧版", "Document", "Document", transitive=True),
        R("updates", "更新", "文档更新其他文档", "Document", "Document"),
        R("has_field", "含字段", "协议首部包含某字段", "Protocol", "MessageField"),
        R("operates_at", "工作于", "协议所属分层", "Protocol", "Layer"),
        R("keyword_of", "关键字属于", "规范要求使用的关键字", "Obligation", "NormativeKeyword"),
        R("requires", "要求", "规范要求约束某协议行为", "Document", "Obligation"),
        R("depends_on", "依赖", "协议依赖另一协议", "Protocol", "Protocol"),
        R("has_extension", "含扩展", "协议的扩展项", "Protocol", "Extension"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("rfc_number", "RFC 编号", "RFC", "xsd:integer"),
                   A("status", "标准状态", "RFC", "xsd:string"),
                   A("section_number", "章节号", "Section"),
                   A("keyword_level", "规范性强度", "NormativeKeyword"),
                   A("port_number", "端口号", "Port", "xsd:integer")],
    "fusion": {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.2}},
    "fixture": None,   # 用真实 RFC 文本，见 scripts/fetch_corpus.py --provider rfc
    "patterns": {
        "entity_patterns": [
            {"type": "RFC", "regex": r"\bRFC[\s-]?(\d{3,5})\b", "id_template": "rfc:{1}",
             "label_template": "RFC {1}", "flags": ["IGNORECASE"]},
            {"type": "Section", "regex": r"(?m)^\s{0,3}(\d{1,2}(?:\.\d{1,2}){0,3})\.\s+([A-Z][^\n]{2,70})$",
             "id_template": "sec:{doc}:{1}", "label_template": "{1} {2}", "flags": ["MULTILINE"]},
            {"type": "NormativeKeyword",
             "regex": r"\b(MUST NOT|SHOULD NOT|NOT RECOMMENDED|MUST|SHOULD|RECOMMENDED|MAY|OPTIONAL|REQUIRED|SHALL)\b",
             "id_template": "kw:{1}", "label_template": "{1}"},
            {"type": "Port", "regex": r"(?i)\bport\s*(?:number)?\s*[:=]?\s*(\d{1,5})\b",
             "id_template": "port:{1}", "label_template": "Port {1}"},
        ],
        "relations": [
            {"name": "obsoletes", "relation": "obsoletes", "source_type": "RFC",
             "target_type": "RFC", "trigger": r"(?i)\bobsolet"},
            {"name": "updates", "relation": "updates", "source_type": "RFC",
             "target_type": "RFC", "trigger": r"(?i)\bupdates?\b"},
            {"name": "cites", "relation": "cites", "source_type": "RFC",
             "target_type": "RFC", "trigger": r"(?i)\b(refer|see|specified in|defined in|consider)"},
            {"name": "operates_at", "relation": "operates_at", "source_type": "Protocol",
             "target_type": "Layer", "trigger": r"(?i)\b(layer|分层|层)\b"},
            {"name": "has_field", "relation": "has_field", "source_type": "Protocol",
             "target_type": "MessageField", "trigger": r"(?i)\b(field|header|域|首部|字段)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "Protocol": ["TCP", "UDP", "IPv4", "IPv6", "ICMP", "ICMPv6", "ARP", "BGP", "OSPF", "IS-IS",
                     "DNS", "HTTP", "HTTPS", "TLS", "QUIC", "SCTP", "DCCP", "DHCP", "NAT", "MPLS",
                     "RSVP", "Ethernet", "PPP", "SMTP", "SSH", "SNMP", "NTP", "RTP", "GRE", "IPsec"],
        "Layer": ["Application Layer", "Transport Layer", "Internet Layer", "Link Layer",
                  "Network Access Layer", "Physical Layer", "Session Layer", "Presentation Layer",
                  "应用层", "传输层", "网络层", "链路层", "物理层"],
        "MessageField": ["Checksum", "Sequence Number", "Acknowledgment Number", "Window",
                         "Flags", "Options", "Source Port", "Destination Port", "Hop Limit",
                         "Traffic Class", "Flow Label", "Payload Length", "Next Header",
                         "Header Length", "Urgent Pointer", "Data Offset", "Reserved",
                         "Version", "Type of Service", "Total Length", "Identification",
                         "Fragment Offset", "Time to Live", "Protocol Number",
                         "Initial Sequence Number", "Maximum Segment Size"],
        "Extension": ["Extension Header", "Hop-by-Hop Options", "Router Alert", "Timestamp Option",
                      "Window Scale", "Selective Acknowledgment", "Path MTU Discovery"],
        "NormativeKeyword": ["MUST", "MUST NOT", "SHOULD", "SHOULD NOT", "MAY", "REQUIRED",
                            "RECOMMENDED", "OPTIONAL", "NOT RECOMMENDED", "SHALL"],
    },
    "gold": [
        # 全部条目已用脚本核对：label 必须在对应文档中真实出现字面量
        # （校验方式见 scripts/check_gold.py）。教学要点：金标准是"事实真值"，
        # 不是"方法能抽到什么"——方法抽不到就是 recall 损失，不许改金标准迁就方法。
        {"type": "Protocol", "label": "TCP", "doc": "rfc9293"},
        {"type": "Protocol", "label": "UDP", "doc": "rfc768"},
        {"type": "Protocol", "label": "IPv6", "doc": "rfc8200"},
        {"type": "Protocol", "label": "Internet Protocol", "doc": "rfc791"},
        {"type": "Protocol", "label": "ICMPv6", "doc": "rfc8200"},
        {"type": "Layer", "label": "Transport Layer", "doc": "rfc9293"},
        {"type": "Layer", "label": "Internet Layer", "doc": "rfc8200"},
        {"type": "MessageField", "label": "Checksum", "doc": "rfc9293"},
        {"type": "MessageField", "label": "Sequence Number", "doc": "rfc9293"},
        {"type": "MessageField", "label": "Window", "doc": "rfc9293"},
        {"type": "MessageField", "label": "Initial Sequence Number", "doc": "rfc9293"},
        {"type": "MessageField", "label": "Hop Limit", "doc": "rfc8200"},
        {"type": "MessageField", "label": "Flow Label", "doc": "rfc8200"},
        {"type": "MessageField", "label": "Payload Length", "doc": "rfc8200"},
        {"type": "MessageField", "label": "Source Port", "doc": "rfc768"},
        {"type": "RFC", "label": "RFC 793", "doc": "rfc9293"},
        {"type": "RFC", "label": "RFC 2460", "doc": "rfc8200"},
        {"type": "RFC", "label": "RFC 2119", "doc": "rfc9293"},
        {"type": "NormativeKeyword", "label": "MUST", "doc": "rfc2119"},
        {"type": "NormativeKeyword", "label": "SHOULD", "doc": "rfc2119"},
        {"type": "NormativeKeyword", "label": "MAY", "doc": "rfc2119"},
        # 三元组（19 条）
        {"head": "RFC 9293", "head_type": "RFC", "relation": "obsoletes",
         "tail": "RFC 793", "tail_type": "RFC", "doc": "rfc9293"},
        {"head": "RFC 8200", "head_type": "RFC", "relation": "obsoletes",
         "tail": "RFC 2460", "tail_type": "RFC", "doc": "rfc8200"},
        {"head": "RFC 9293", "head_type": "RFC", "relation": "cites",
         "tail": "RFC 2119", "tail_type": "RFC", "doc": "rfc9293"},
        {"head": "RFC 9293", "head_type": "RFC", "relation": "cites",
         "tail": "RFC 8200", "tail_type": "RFC", "doc": "rfc9293"},
        {"head": "TCP", "head_type": "Protocol", "relation": "operates_at",
         "tail": "Transport Layer", "tail_type": "Layer", "doc": "rfc9293"},
        {"head": "UDP", "head_type": "Protocol", "relation": "operates_at",
         "tail": "Transport Layer", "tail_type": "Layer", "doc": "rfc8200"},
        {"head": "IPv6", "head_type": "Protocol", "relation": "operates_at",
         "tail": "Internet Layer", "tail_type": "Layer", "doc": "rfc8200"},
        {"head": "TCP", "head_type": "Protocol", "relation": "has_field",
         "tail": "Checksum", "tail_type": "MessageField", "doc": "rfc9293"},
        {"head": "TCP", "head_type": "Protocol", "relation": "has_field",
         "tail": "Sequence Number", "tail_type": "MessageField", "doc": "rfc9293"},
        {"head": "TCP", "head_type": "Protocol", "relation": "has_field",
         "tail": "Window", "tail_type": "MessageField", "doc": "rfc9293"},
        {"head": "TCP", "head_type": "Protocol", "relation": "has_field",
         "tail": "Initial Sequence Number", "tail_type": "MessageField", "doc": "rfc9293"},
        {"head": "IPv6", "head_type": "Protocol", "relation": "has_field",
         "tail": "Hop Limit", "tail_type": "MessageField", "doc": "rfc8200"},
        {"head": "IPv6", "head_type": "Protocol", "relation": "has_field",
         "tail": "Flow Label", "tail_type": "MessageField", "doc": "rfc8200"},
        {"head": "IPv6", "head_type": "Protocol", "relation": "has_field",
         "tail": "Payload Length", "tail_type": "MessageField", "doc": "rfc8200"},
        {"head": "UDP", "head_type": "Protocol", "relation": "has_field",
         "tail": "Source Port", "tail_type": "MessageField", "doc": "rfc768"},
        {"head": "Internet Protocol", "head_type": "Protocol", "relation": "has_field",
         "tail": "Checksum", "tail_type": "MessageField", "doc": "rfc791"},
        {"head": "IPv6", "head_type": "Protocol", "relation": "depends_on",
         "tail": "ICMPv6", "tail_type": "Protocol", "doc": "rfc8200"},
        {"head": "TCP", "head_type": "Protocol", "relation": "depends_on",
         "tail": "Internet Protocol", "tail_type": "Protocol", "doc": "rfc9293"},
    ],
    "aliases": {
        "IPv6": ["Internet Protocol version 6", "IP version 6"],
        "IPv4": ["Internet Protocol version 4", "IP version 4"],
        "TCP": ["Transmission Control Protocol"],
        "UDP": ["User Datagram Protocol"],
        "RFC 9293": ["RFC9293"],
        "RFC 8200": ["RFC8200"],
    },
}

# --------------------------------------------------------------------------- #
# T6 AI 数据中心高性能网络
# --------------------------------------------------------------------------- #
TOPICS["t6-ai-dcn"] = {
    "title": "AI 数据中心高性能网络架构知识图谱（RoCE / MRC / SRv6 / 多平面）",
    "description": "把协议、架构技术、组件、失效模式与收益/代价连成技术图谱，支撑选型对比与故障模式分析。",
    "namespace": "http://kgcourse.org/ontology/ai-dcn#",
    "version": "v1.0",
    "source_url": "https://www.opencompute.org/",
    "classes": [
        C("TechObject", "技术对象", "AI 网络域顶层概念"),
        C("Protocol", "网络协议", "RoCE/IB/UEC/MRC 等", "TechObject"),
        C("Architecture", "架构范式", "多平面/无阻塞/Spine-Leaf 等", "TechObject"),
        C("Technique", "关键技术", "packet spraying/源路由/拥塞控制", "TechObject"),
        C("Component", "组件", "GPU/NIC/交换机/光模块", "TechObject"),
        C("Standard", "标准组织与规范", "OCP/UEC/IETF IBTA", "TechObject"),
        C("Document", "文献", "规范文档、论文、白皮书", "TechObject"),
        C("Benefit", "收益", "吞吐/成本/功耗/弹性等", "TechObject"),
        C("FailureMode", "失效模式", "链路抖动/交换机重启/拥塞", "TechObject"),
        C("Workload", "负载类型", "同步训练/推理/checkpoint", "TechObject"),
    ],
    "relations": [
        R("extends", "扩展自", "协议/技术扩展自另一技术", "TechObject", "TechObject"),
        R("uses", "使用", "架构/协议使用某技术", "TechObject", "TechObject"),
        R("enables", "使能", "技术使能某能力", "Technique", "Benefit"),
        R("replaces", "替代", "新技术替代旧机制", "TechObject", "TechObject"),
        R("mitigates", "缓解", "机制缓解某失效模式", "TechObject", "FailureMode"),
        R("specified_in", "规范于", "技术在哪个文档/标准中定义", "TechObject", "Document"),
        R("implemented_in", "实现于", "技术在哪些组件中实现", "TechObject", "Component"),
        R("optimized_for", "面向负载", "架构面向某类负载优化", "Architecture", "Workload"),
        R("has_constraint", "受限于", "技术的约束条件", "TechObject", "FailureMode"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("bandwidth_gbps", "带宽", "TechObject", "xsd:decimal"),
                   A("tier_count", "交换层级", "Architecture", "xsd:integer"),
                   A("source_url", "来源链接", "Document")],
    "fusion": {"weights": {"rule": 0.9, "model": 0.8, "llm": 1.3}},
    "fixture": "fixtures/ai_dcn_notes.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "Protocol", "regex": r"(?i)\b(MRC|RoCEv2|RoCE|InfiniBand|UEC 1\.\d|SRv6)\b",
             "id_template": "proto:{1}", "label_template": "{1}"},
            {"type": "Technique", "regex": r"(?i)\b(packet spraying|packet trimming|source routing|"
                                            r"multi-plane|multi-path|load balancing)\b",
             "id_template": "tech:{1}", "label_template": "{1}"},
            {"type": "FailureMode", "regex": r"(?i)\b(link flap|path failure|congestion|packet loss|"
                                            r"incast|switch reboot)\b",
             "id_template": "fm:{1}", "label_template": "{1}"},
            {"type": "Component", "regex": r"(?i)\b(400G|800G|100G)\b", "id_template": "comp:{1}",
             "label_template": "{1}"},
            {"type": "Standard", "regex": r"(?i)\b(OCP|UEC|IETF|IBTA|Ultra Ethernet Consortium)\b",
             "id_template": "std:{1}", "label_template": "{1}"},
        ],
        "relations": [
            {"name": "uses", "relation": "uses", "source_type": "Protocol",
             "target_type": "Technique", "trigger": r"(?i)\b(uses|采用|使用|基于)\b"},
            {"name": "mitigates", "relation": "mitigates", "source_type": "Technique",
             "target_type": "FailureMode", "trigger": r"(?i)\b(avoid|eliminate|mitigat|规避|消除|缓解)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "Benefit": ["lower power", "fewer components", "path diversity", "failure resilience",
                    "higher utilization", "低功耗", "组件更少", "路径多样性", "故障弹性", "利用率"],
        "Workload": ["synchronous training", "checkpoint", "inference", "all-reduce",
                     "同步训练", "检查点", "推理"],
        "Component": ["GPU", "NIC", "switch", "transceiver", "optics", "交换机", "光模块", "网卡"],
    },
    "gold": [
        {"type": "Protocol", "label": "MRC", "doc": "ai_dcn_notes"},
        {"type": "Protocol", "label": "SRv6", "doc": "ai_dcn_notes"},
        {"type": "FailureMode", "label": "congestion", "doc": "ai_dcn_notes"},
        {"head": "MRC", "head_type": "Protocol", "relation": "uses",
         "tail": "packet spraying", "tail_type": "Technique", "doc": "ai_dcn_notes"},
    ],
}

# --------------------------------------------------------------------------- #
# T7 网络安全等级保护合规
# --------------------------------------------------------------------------- #
TOPICS["t7-mlps-compliance"] = {
    "title": "网络安全等级保护（等保 2.0）合规知识图谱",
    "description": "把标准条款、控制项、等级、资产与合规证据连成合规图谱，支撑差距分析与整改清单生成。",
    "namespace": "http://kgcourse.org/ontology/mlps#",
    "version": "v1.0",
    "source_url": "https://openstd.samr.gov.cn/",
    "classes": [
        C("ComplianceObject", "合规对象", "合规域顶层概念"),
        C("Standard", "标准/法规", "GB/T 22239、网络安全法等", "ComplianceObject"),
        C("Clause", "条款", "标准中的编号条款", "ComplianceObject"),
        C("ControlItem", "控制项", "可测评的控制要求", "ComplianceObject"),
        C("ControlFamily", "控制类", "安全物理环境/通信网络/区域边界等", "ComplianceObject"),
        C("Level", "安全保护等级", "第一级至第五级", "ComplianceObject"),
        C("Asset", "被保护对象", "系统/网络/主机/数据", "ComplianceObject"),
        C("Evidence", "合规证据", "配置截图/日志/制度文档", "ComplianceObject"),
        C("Risk", "风险项", "未满足要求的风险", "ComplianceObject"),
        C("Role", "责任角色", "责任部门/岗位", "ComplianceObject"),
    ],
    "relations": [
        R("contains_clause", "包含条款", "标准包含条款", "Standard", "Clause"),
        R("has_control", "包含控制项", "条款对应的控制项", "Clause", "ControlItem"),
        R("belongs_to_family", "归属控制类", "控制项所属安全类", "ControlItem", "ControlFamily"),
        R("requires_level", "适用于等级", "控制项适用于哪一等级", "ControlItem", "Level"),
        R("applies_to", "适用于", "控制项适用对象", "ControlItem", "Asset"),
        R("satisfied_by", "由证据满足", "控制项由合规证据支撑", "ControlItem", "Evidence"),
        R("catches_risk", "识别风险", "未满足则产生风险", "ControlItem", "Risk"),
        R("owned_by_role", "责任角色", "控制项责任角色", "ControlItem", "Role"),
        R("quoted_from", "引用自", "条款引用上位法规", "Clause", "Standard"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("clause_id", "条款号", "Clause"),
                   A("level_no", "等级", "Level", "xsd:integer"),
                   A("evidence_type", "证据类型", "Evidence")],
    "fusion": {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.2}},
    "fixture": "fixtures/mlps_clause_sample.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "Standard", "regex": r"(?i)\b(GB/T\s?22239[-—]\d{4}|GB/T\s?28448[-—]\d{4}|"
                                          r"中华人民共和国网络安全法)\b",
             "id_template": "std:{1}", "label_template": "{1}"},
            {"type": "Clause", "regex": r"(?m)^\s*(\d{1,2}(?:\.\d{1,2}){1,3})\s+([^\n]{2,60})$",
             "id_template": "clause:{1}", "label_template": "{1} {2}"},
            {"type": "Level", "regex": r"第([一二三四五])级", "id_template": "lvl:{1}",
             "label_template": "第{1}级"},
        ],
        "relations": [
            {"name": "belongs_to_family", "relation": "belongs_to_family", "source_type": "Clause",
             "target_type": "ControlFamily", "trigger": r"(?i)\b(要求|应|需)\b"},
            {"name": "quoted_from", "relation": "quoted_from", "source_type": "Clause",
             "target_type": "Standard", "trigger": r"(?i)\b(依据|引用|按照)\b"},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "ControlFamily": ["安全物理环境", "安全通信网络", "安全区域边界", "安全计算环境",
                          "安全管理中心", "安全管理制度", "安全管理机构", "安全管理人员",
                          "安全建设管理", "安全运维管理"],
        "Asset": ["网络设备", "安全设备", "服务器", "数据库", "终端", "业务系统", "通信线路",
                  "机房", "重要数据"],
        "Evidence": ["配置截图", "审计日志", "制度文档", "测评报告", "培训记录", "备份记录",
                     "应急预案", "变更单"],
        "Risk": ["未授权访问", "数据泄露", "拒绝服务", "越权操作", "日志缺失", "弱口令"],
        "Role": ["网络管理员", "系统管理员", "安全管理员", "审计管理员", "责任人"],
    },
    "gold": [
        {"type": "ControlFamily", "label": "安全区域边界", "doc": "mlps_clause_sample"},
        {"type": "Asset", "label": "网络设备", "doc": "mlps_clause_sample"},
        {"head": "GB/T 22239-2019", "head_type": "Standard", "relation": "contains_clause",
         "tail": "8.1.3 安全区域边界", "tail_type": "Clause", "doc": "mlps_clause_sample"},
    ],
}

# --------------------------------------------------------------------------- #
# T8（备选/进阶）网络配置即代码
# --------------------------------------------------------------------------- #
TOPICS["t8-netconfig"] = {
    "title": "网络设备配置知识图谱与配置生成校验（进阶选题）",
    "description": "把厂商命令、配置块、意图与合规检查规则连成图，支撑「自然语言意图 → 配置片段 → 校验」的闭环。",
    "namespace": "http://kgcourse.org/ontology/netconfig#",
    "version": "v1.0",
    "source_url": "https://github.com/batfish/batfish",
    "classes": [
        C("ConfigObject", "配置对象", "配置域顶层概念"),
        C("Command", "命令", "厂商 CLI 命令", "ConfigObject"),
        C("ConfigBlock", "配置块", "接口/VLAN/路由进程等配置段", "ConfigObject"),
        C("Parameter", "参数", "命令参数及取值范围", "ConfigObject"),
        C("Intent", "配置意图", "业务意图（如「提供 DHCP 服务」）", "ConfigObject"),
        C("CheckRule", "校验规则", "Batfish/自定义合规检查", "ConfigObject"),
        C("Platform", "平台型号", "厂商与型号", "ConfigObject"),
        C("Risk", "配置风险", "错误配置导致的后果", "ConfigObject"),
    ],
    "relations": [
        R("has_param", "含参数", "命令参数", "Command", "Parameter"),
        R("in_block", "属于配置块", "命令出现在配置块中", "Command", "ConfigBlock"),
        R("implements", "实现意图", "配置块实现业务意图", "ConfigBlock", "Intent"),
        R("violates", "违反", "配置违反校验规则", "ConfigBlock", "CheckRule"),
        R("causes", "导致", "错误配置导致风险", "ConfigBlock", "Risk"),
        R("available_on", "可用平台", "命令支持的平台", "Command", "Platform"),
        R("mentioned_in", "出现在", "实体出现在来源文档中（结构关系）", None, None),
    ],
    "attributes": [A("syntax", "语法", "Command"), A("vendor", "厂商", "Platform")],
    "fusion": {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.2}},
    "fixture": "fixtures/device_config_sample.txt",
    "patterns": {
        "entity_patterns": [
            {"type": "ConfigBlock", "regex": r"(?m)^interface\s+(\S+)", "id_template": "block:if:{1}",
             "label_template": "interface {1}"},
            {"type": "ConfigBlock", "regex": r"(?m)^router\s+(ospf|bgp)\s+(\S+)",
             "id_template": "block:{1}:{2}", "label_template": "router {1} {2}"},
            {"type": "Command", "regex": r"(?m)^\s{1,4}(ip address|switchport|description|"
                                         r"neighbor|network|redistribute|shutdown)\b",
             "id_template": "cmd:{1}", "label_template": "{1}"},
        ],
        "relations": [
            {"name": "in_block", "relation": "in_block", "source_type": "Command",
             "target_type": "ConfigBlock", "trigger": None},
        ],
        "structural": {"mentioned_in": True},
    },
    "lexicons": {
        "Intent": ["提供 DHCP 服务", "实现双上行冗余", "隔离访客网络", "限制管理面访问",
                   "route summarization", "access control"],
        "Risk": ["单点故障", "路由环路", "广播风暴", "未授权访问", "配置漂移"],
        "Platform": ["Cisco IOS", "Huawei VRP", "Juniper JunOS", "Arista EOS", "H3C Comware"],
    },
    "gold": [
        {"type": "ConfigBlock", "label": "interface Gi0/1", "doc": "device_config_sample"},
        {"type": "Command", "label": "ip address", "doc": "device_config_sample"},
    ],
}


# --------------------------------------------------------------------------- #
# 材料化
# --------------------------------------------------------------------------- #
def _fixtures() -> dict[str, tuple[str, str]]:
    """离线示意语料（**非原始数据集**，仅供流水线冒烟；真实数据见文档与 fetch_corpus.py）。"""
    return {
        "t1-net-assets": ("campus_network.txt", """# 校园网运维台账摘录（示意语料，用于流水线冒烟）
hostname CORE-SW-01
description 主数据中心核心交换机 Cisco N9K-C93180
Gi0/1 uplink 连接 ACC-SW-12 Gi0/24，链路速率 10Gbps，互联 VLAN 10
Gi0/2 ip address 10.10.20.1/24 作为 VLAN 20 网关
VLAN 20 配置于核心交换机，服务于教学楼
hostname ACC-SW-12
Gi0/1 ip address 10.10.20.0/24 网段内的网关地址 10.10.20.254
Gi0/24 uplink 对接 CORE-SW-01 Gi0/1
该设备角色为接入交换机，厂商为 Huawei，位于教学楼
服务：DHCP、NTP、SNMP 在核心交换机上启用
INC-20260714 故障事件：ACC-SW-12 上联链路中断导致 VLAN 20 业务中断，受影响设备包含 CORE-SW-01
"""),
        "t2-cve-attack": ("cve_advisory_sample.txt", """# 漏洞公告与攻击技术映射摘录（示意语料，字段结构取自 CVE/ATT&CK 真实模式）
CVE-2024-3400 存在于 PAN-OS GlobalProtect 特性中，属于 CWE-77（命令注入）。
该漏洞影响产品 cpe:2.3:o:paloaltonetworks:pan-os:*:*:*:*:*:*:*:*，CVSS 10.0。
攻击者可通过构造请求实现命令注入，对应 CAPEC-248（Command Injection），
在 ATT&CK 中该手法映射到 T1190（Exploit Public-Facing Application），归属 TA0001 Initial Access。
该漏洞已被实际利用（known_exploited），对应安全公告 GHSA-xxxx-xxxx-xxxx。
检测：sigma pan-os-command-injection 规则可检测该行为。
缓解措施：network segmentation 与 patch management。
"""),
        "t3-log-rca": ("network_device_log_sample.txt", """# 网络设备与主机日志摘录（示意语料，格式贴近 Loghub 的 Linux/OpenSSH 与 BGL 日志）
Jul 14 03:12:07 core-sw-01 bgpd[812]: BGP peer down to 10.0.0.2 due to hold timer expired
Jul 14 03:12:11 core-sw-01 bgpd[812]: interface down: Te0/1 line protocol down
Jul 14 03:12:12 agg-sw-03 syslog-ng[2201]: link flapped on Te0/1
Jul 14 03:12:15 node-17 kubelet[991]: packet loss detected on overlay tunnel, jitter increased
Jul 14 03:12:40 edge-rt-02 ospfd[745]: BGP peer down caused by fiber cut on uplink
Jul 14 03:13:02 core-sw-01 bgpd[812]: traffic drop observed on vlan 20 due to blackhole route
Jul 14 03:15:20 core-sw-01 root: failover triggered, switchover to backup path after restart
# 处置：回滚配置 rollback，随后 packet loss 恢复
"""),
        "t4-bgp-routing": ("bgp_update_sample.txt", """# BGP 路由事件摘录（示意语料，AS_PATH 与采集点命名遵循 RouteViews/RIS 惯例）
BGP update observed at collector route-views2 for prefix 203.0.113.0/24
AS_PATH: 64500 64510 12345  ->  前缀由 AS12345 始发
AS12345 owned_by ExampleNet, prefix 203.0.113.0/24 authorized_by ROA (RPKI valid)
BGP hijack detected: AS66666 announced 203.0.113.0/24 with AS_PATH 64600 66666
Route leak detected involving AS64600 and AS12345
collector rrc00 also observed the same prefix with AS_PATH 64500 64510 12345
MOAS conflict for 203.0.113.0/24 between AS12345 and AS66666
"""),
        "t5-protocol-rfc": ("", ""),   # 用真实 RFC 文本
        "t6-ai-dcn": ("ai_dcn_notes.txt", """# AI 数据中心网络技术笔记（示意语料，事实点来自 OCP MRC 公开资料与 UEC 规范口径）
MRC (Multipath Reliable Connection) 是面向 AI 超算互连的协议，扩展自 RoCEv2。
MRC uses packet spraying：把一次传输的报文分散到数百条路径上，从而 avoid congestion。
MRC uses SRv6 source routing，sender 将完整交换路径编码进 IPv6 目的地址，
交换机使用静态转发表，消除了动态路由（如 BGP）带来的 link flap 与 switch reboot 影响。
架构上采用 multi-plane：单个 800G 接口拆成 8 条 100G 链路接入不同交换机，
带来 path diversity 与 failure resilience，同时降低 lower power 与 fewer components。
该方案由 OCP 主导开源，规范文档属于 Standard OCP；Ultra Ethernet Consortium 也推进类似能力。
失效模式：packet loss、incast、path failure。机制上通过 packet trimming 与路径快速退役缓解。
负载类型：synchronous training 与 checkpoint 对 AllReduce 的时延最敏感。
"""),
        "t7-mlps-compliance": ("mlps_clause_sample.txt", """# 网络安全等级保护基本要求摘录（示意语料，编号与标题结构依据 GB/T 22239-2019）
依据 GB/T 22239-2019《信息安全技术 网络安全等级保护基本要求》
8.1.3 安全区域边界
8.1.3.1 边界防护
要求：应保证跨越边界的访问和数据流通过边界设备提供的受控接口进行通信。
要求：应能够对非授权设备私自联到内部网络的行为进行检查或限制。
适用于第三级系统；适用对象包括网络设备、安全设备、业务系统。
证据：配置截图、审计日志、测评报告。
未满足则识别风险：未授权访问、数据泄露。
责任角色：网络管理员、安全管理员。
8.1.4 安全计算环境
要求：应对登录的用户进行身份标识和鉴别，身份标识具有唯一性。
"""),
        "t8-netconfig": ("device_config_sample.txt", """# 设备配置摘录（示意语料，语法取自 Cisco IOS / Huawei VRP 常见形态）
hostname ACC-SW-12
!
interface Gi0/1
 description uplink to CORE-SW-01
 ip address 10.10.20.254 255.255.255.0
 switchport mode trunk
!
interface Vlanif20
 ip address 10.10.20.254 255.255.255.0
!
router ospf 1
 network 10.10.20.0 0.0.0.255 area 0
 redistribute connected
!
# 意图：提供 DHCP 服务、实现双上行冗余；风险：单点故障、广播风暴
"""),
    }


def write_topic(tid: str, spec: dict, force: bool) -> None:
    tdir = ROOT / "topics" / tid
    tdir.mkdir(parents=True, exist_ok=True)

    topic_yaml = {
        "id": tid,
        "title": spec["title"],
        "description": spec["description"],
        "namespace": spec["namespace"],
        "version": spec.get("version", "v1.0"),
        "source_url": spec.get("source_url", ""),
        "corpus_glob": "data/corpus/%s/*.txt" % tid,
        "fusion": spec.get("fusion", {"weights": {"rule": 1.0, "model": 0.8, "llm": 1.2}}),
    }
    seed = {
        "namespace": spec["namespace"],
        "title": spec["title"],
        "description": spec["description"],
        "version": spec.get("version", "v1.0"),
        "source_url": spec.get("source_url", ""),
        "classes": spec["classes"],
        "relations": spec["relations"],
        "attributes": spec.get("attributes", []),
    }
    files = {
        "topic.yaml": _yaml(topic_yaml),
        "ontology.json": json.dumps(seed, ensure_ascii=False, indent=2) + "\n",
    }
    if spec.get("patterns"):
        files["patterns.yaml"] = _yaml(spec["patterns"])
    if spec.get("lexicons"):
        files["lexicons.yaml"] = _yaml(spec["lexicons"])
    if spec.get("aliases"):
        files["aliases.yaml"] = _yaml(spec["aliases"])
    files["gold.jsonl"] = "\n".join(
        json.dumps(g, ensure_ascii=False) for g in spec.get("gold", [])
    ) + ("\n" if spec.get("gold") else "")
    files["README.md"] = spec.get("readme") or _topic_readme(tid, spec)

    for name, content in files.items():
        p = tdir / name
        if p.exists() and not force:
            continue
        p.write_text(content, encoding="utf-8")

    # 离线示意语料
    fix = _fixtures().get(tid)
    if fix and fix[0]:
        (tdir / "fixtures").mkdir(exist_ok=True)
        fp = tdir / "fixtures" / fix[0]
        if not fp.exists() or force:
            fp.write_text(fix[1], encoding="utf-8")


def _topic_readme(tid: str, spec: dict) -> str:
    return f"""# 选题 `{tid}` — {spec['title']}

{spec['description']}

## 语料

- 真实数据集/标准：见主文档《知识图谱技术与应用·网络工程实践作业方案》该选题小节
  （source_url: {spec.get('source_url', '—')}）
- 脚手架自带 `fixtures/`：**小型示意语料**，只用于把三阶段流水线跑通；
  正式提交必须换成真实数据，并在报告中写明数据来源、版本、下载日期。

## 命令

```bash
python -m kgc.ontology --topic {tid}          # 阶段一：本体 → TTL/JSON
python -m kgc.ontology --topic {tid} --check  # 本体自检
python -m kgc.rule    --topic {tid}           # 阶段二·方法A（规则）
python -m kgc.model   --topic {tid}           # 阶段二·方法B（模型）
python -m kgc.llm     --topic {tid} --from-file <llm输出.json>   # 阶段二·方法C（LLM）
python -m kgc.fuse    --topic {tid}           # 三方法融合 + 消歧
python -m kgc.kg      --topic {tid}           # 建图 → JSON/TTL/GraphML/Cytoscape
python -m kgc.evaluate --topic {tid}          # 对金标准评测
python -m kgc.agent_tools --topic {tid} stats # 阶段三：图谱查询
python -m kgc.mcp_server --topic {tid}        # 阶段三：暴露为 MCP 工具给 Intellect
```

## 需要学生补全的部分

1. `patterns.yaml`：本选题的规则/模板（当前为示例，需按真实语料补全并给出命中率）。
2. `lexicons.yaml`：领域词典（建议 ≥80 条术语，注明来源）。
3. `gold.jsonl`：金标准 20–30 条（关系 ≥10，4 周版口径，时间充裕可扩到 30–60 条），两人独立标注 + 交叉核对，自检须通过（`scripts/check_gold.py`）。
4. `ontology.json`：按真实数据扩展类/关系（≥10 类 / ≥10 关系），并说明设计依据。
"""


def _yaml(obj):
    import yaml

    return yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, width=120)


def main() -> None:
    force = "--force" in sys.argv
    for tid, spec in TOPICS.items():
        write_topic(tid, spec, force)
        print(f"[gen] topics/{tid}")
    print(f"[gen] 共 {len(TOPICS)} 个选题")
    if force:
        print("[gen] --force：已覆盖同名文件")


if __name__ == "__main__":
    main()
