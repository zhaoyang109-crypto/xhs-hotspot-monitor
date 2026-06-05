"""
邀请码管理模块
支持邀请码的生成、验证、使用、统计等功能
"""

import random
import string
import hashlib
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from functools import wraps
from flask import request, jsonify

# ==================== 数据存储 ====================

# 邀请码数据文件路径
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'invite_codes.json')

# 默认管理员邀请码（首次使用）
MASTER_CODES = ['ADMIN2026', 'HOTSPOTVIP', 'CATPAW888']

# 邀请码数据结构
# {
#     "codes": {
#         "CODE_STRING": {
#             "code": "XXXXXX",
#             "created_by": "admin/user_id",
#             "created_at": "2026-06-05 12:00:00",
#             "expires_at": None,  # 或过期时间
#             "max_uses": 10,
#             "used_count": 0,
#             "used_by": [],       # 使用者列表
#             "status": "active",   # active / expired / disabled
#             "remark": ""
#         }
#     },
#     "users": {
#         "user_id": {
#             "name": "",
#             "activated_at": "2026-06-05 12:00:00",
#             "used_code": "XXXXXX",
#             "role": "user",        # admin / user
#             "login_count": 0,
#             "last_login": None
#         }
#     },
#     "settings": {
#         "require_invite": True,
#         "code_length": 6,
#         "default_max_uses": 10,
#         "code_expiry_days": 30,
#         "allow_user_generate": True,
#         "user_generate_quota": 3
#     }
# }


class InviteCodeManager:
    """邀请码管理器"""

    def __init__(self):
        self.data = self._load_data()

    def _load_data(self) -> dict:
        """加载数据文件"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass

        # 初始化默认数据
        initial_data = {
            "codes": {},
            "users": {},
            "settings": {
                "require_invite": True,
                "code_length": 6,
                "default_max_uses": 10,
                "code_expiry_days": 30,
                "allow_user_generate": True,
                "user_generate_quota": 3
            }
        }

        # 注册管理员邀请码
        for code in MASTER_CODES:
            initial_data["codes"][code] = {
                "code": code,
                "created_by": "system",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "expires_at": None,
                "max_uses": 9999,
                "used_count": 0,
                "used_by": [],
                "status": "active",
                "remark": "系统管理员预置码"
            }

        self._save_data(initial_data)
        return initial_data

    def _save_data(self, data=None):
        """保存数据到文件"""
        if data is not None:
            self.data = data
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _generate_code_string(self, length=6) -> str:
        """生成随机邀请码字符串"""
        # 排除容易混淆的字符: 0/O, 1/I/L
        chars = string.ascii_uppercase + string.digits
        exclude = set('01IL0O')
        chars = ''.join(c for c in chars if c not in exclude)

        while True:
            code = ''.join(random.choices(chars, k=length))
            # 确保不重复
            if code not in self.data["codes"]:
                return code

    # ==================== 核心功能 ====================

    def create_code(self, creator_id: str, max_uses: int = None,
                    expiry_days: int = None, remark: str = "") -> Dict:
        """
        创建新邀请码
        :param creator_id: 创建者ID
        :param max_uses: 最大使用次数
        :param expiry_days: 有效期（天），None表示永不过期
        :param remark: 备注
        """
        settings = self.data["settings"]
        code_length = settings.get("code_length", 6)

        if max_uses is None:
            max_uses = settings.get("default_max_uses", 10)

        code_str = self._generate_code_string(code_length)

        expires_at = None
        if expiry_days is not None and expiry_days > 0:
            expires_at = (datetime.now() + timedelta(days=expiry_days)).strftime("%Y-%m-%d %H:%M:%S")

        code_info = {
            "code": code_str,
            "created_by": creator_id,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "expires_at": expires_at,
            "max_uses": max_uses,
            "used_count": 0,
            "used_by": [],
            "status": "active",
            "remark": remark or f"由 {creator_id} 创建"
        }

        self.data["codes"][code_str] = code_info
        self._save_data()

        return {"success": True, "code": code_info}

    def batch_create_codes(self, creator_id: str, count: int = 5,
                           max_uses: int = None, remark: str = "") -> Dict:
        """批量创建邀请码"""
        results = []
        errors = []

        # 检查配额
        user_codes = [c for c in self.data["codes"].values()
                     if c["created_by"] == creator_id]
        if creator_id != "admin" and len(user_codes) >= self.data["settings"].get("user_generate_quota", 3):
            return {"success": False, "error": "已达到生成配额上限"}

        actual_count = min(count, 20)  # 单次最多20个
        for _ in range(actual_count):
            result = self.create_code(creator_id, max_uses=max_uses, remark=remark)
            if result["success"]:
                results.append(result["code"])
            else:
                errors.append(result)

        return {
            "success": True,
            "created": len(results),
            "codes": results,
            "errors": len(errors)
        }

    def verify_code(self, code: str) -> Tuple[bool, str, Dict]:
        """
        验证邀请码是否可用
        返回: (是否有效, 消息, 码信息或None)
        """
        code = code.strip().upper()

        if not code:
            return False, "邀请码不能为空", None

        if code not in self.data["codes"]:
            return False, "邀请码不存在", None

        info = self.data["codes"][code]

        # 检查状态
        if info["status"] != "active":
            return False, f"该邀请码已{info['status']}", info

        # 检查有效期
        if info["expires_at"]:
            try:
                expire_time = datetime.strptime(info["expires_at"], "%Y-%m-%d %H:%M:%S")
                if datetime.now() > expire_time:
                    info["status"] = "expired"
                    self._save_data()
                    return False, "该邀请码已过期", info
            except ValueError:
                pass

        # 检查使用次数
        if info["used_count"] >= info["max_uses"]:
            info["status"] = "disabled"
            self._save_data()
            return False, "该邀请码使用次数已达上限", info

        return True, "邀请码有效", info

    def use_code(self, code: str, user_id: str, user_name: str = "") -> Tuple[bool, str]:
        """
        使用邀请码激活/注册用户
        :return: (是否成功, 消息)
        """
        is_valid, msg, info = self.verify_code(code)

        if not is_valid:
            return False, msg

        code = code.strip().upper()
        info = self.data["codes"][code]

        # 检查是否已使用过
        if user_id in info["used_by"]:
            return False, "该账号已使用过此邀请码"

        # 更新邀请码使用记录
        info["used_count"] += 1
        info["used_by"].append({
            "user_id": user_id,
            "user_name": user_name,
            "used_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        # 创建/更新用户
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if user_id in self.data["users"]:
            user = self.data["users"][user_id]
            user["used_code"] = code
            user["activated_at"] = now
        else:
            self.data["users"][user_id] = {
                "name": user_name or user_id,
                "activated_at": now,
                "used_code": code,
                "role": "user",
                "login_count": 1,
                "last_login": now
            }

        self._save_data()
        return True, f"激活成功！欢迎加入热点雷达平台 🎉"

    def get_code_list(self, creator_id: str = None, status: str = None,
                      page: int = 1, page_size: int = 20) -> Dict:
        """获取邀请码列表"""
        codes = list(self.data["codes"].values())

        # 筛选创建者
        if creator_id and creator_id != "admin":
            codes = [c for c in codes if c["created_by"] == creator_id]

        # 筛选状态
        if status:
            codes = [c for c in codes if c["status"] == status]

        # 按创建时间倒序
        codes.sort(key=lambda x: x["created_at"], reverse=True)

        total = len(codes)
        start = (page - 1) * page_size
        end = start + page_size
        paged_codes = codes[start:end]

        # 统计各状态数量
        status_counts = {}
        for c in self.data["codes"].values():
            s = c["status"]
            status_counts[s] = status_counts.get(s, 0) + 1

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "status_counts": status_counts,
            "codes": paged_codes
        }

    def get_code_detail(self, code: str) -> Optional[Dict]:
        """获取单个邀请码详情"""
        code = code.strip().upper()
        return self.data["codes"].get(code)

    def disable_code(self, code: str, operator: str = "admin") -> Tuple[bool, str]:
        """禁用邀请码"""
        code = code.strip().upper()
        if code not in self.data["codes"]:
            return False, "邀请码不存在"

        self.data["codes"][code]["status"] = "disabled"
        self.data["codes"][code]["remark"] += f" | 于 {datetime.now().strftime('%Y-%m-%d %H:%M')} 被 {operator} 禁用"
        self._save_data()
        return True, "已禁用"

    def get_stats(self) -> Dict:
        """获取邀请码统计数据"""
        codes = self.data["codes"].values()
        users = self.data["users"].values()

        total_codes = len(codes)
        active_codes = sum(1 for c in codes if c["status"] == "active")
        total_used = sum(c["used_count"] for c in codes)
        total_users = len(users)

        # 今日新增使用
        today = datetime.now().strftime("%Y-%m-%d")
        today_used = sum(
            1 for c in codes
            for u in c.get("used_by", [])
            if u.get("used_at", "").startswith(today)
        )

        # 各状态分布
        status_breakdown = {}
        for c in codes:
            s = c["status"]
            status_breakdown[s] = status_breakdown.get(s, 0) + 1

        # 最近7天激活趋势
        daily_activations = []
        for i in range(7):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            count = sum(
                1 for u in users
                if u.get("activated_at", "").startswith(date)
            )
            daily_activations.append({"date": date, "count": count})
        daily_activations.reverse()

        # 最活跃的邀请码
        top_codes = sorted(codes, key=lambda x: x["used_count"], reverse=True)[:5]

        return {
            "total_codes": total_codes,
            "active_codes": active_codes,
            "total_used": total_used,
            "total_users": total_users,
            "today_used": today_used,
            "status_breakdown": status_breakdown,
            "daily_activations": daily_activations,
            "top_codes": [
                {"code": c["code"], "used": c["used_count"],
                 "max": c["max_uses"], "creator": c["created_by"]}
                for c in top_codes
            ],
            "settings": self.data["settings"]
        }

    def get_settings(self) -> Dict:
        """获取系统设置"""
        return self.data["settings"]

    def update_settings(self, updates: Dict, operator: str = "admin") -> Dict:
        """更新系统设置"""
        allowed_keys = [
            "require_invite", "code_length", "default_max_uses",
            "code_expiry_days", "allow_user_generate", "user_generate_quota"
        ]

        for key, value in updates.items():
            if key in allowed_keys:
                self.data["settings"][key] = value

        self._save_data()
        return {"success": True, "settings": self.data["settings"]}


# 全局单例
invite_manager = InviteCodeManager()


def get_invite_manager() -> InviteCodeManager:
    """获取邀请码管理器单例"""
    return invite_manager
