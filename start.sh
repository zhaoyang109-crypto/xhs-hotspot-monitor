#!/bin/bash
# 全网热点监测平台启动脚本
cd "$(dirname "$0")/backend"
pip install -r requirements.txt -q
python3 app.py
