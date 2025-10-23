#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库连接测试脚本

使用方法：
    python test_db_connection.py
"""

import os
import sys
import asyncio
from datetime import datetime
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool

# 加载环境变量
load_dotenv()

# 数据库配置
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform')

def test_basic_connection():
    """测试基本的 psycopg2 连接"""
    print("\n" + "="*60)
    print("测试 1: psycopg2 基本连接测试")
    print("="*60)
    
    try:
        # 解析数据库URL
        # postgresql://drama_user:drama_password_2024@localhost:5432/ai_drama_platform
        from urllib.parse import urlparse
        result = urlparse(DATABASE_URL)
        
        conn = psycopg2.connect(
            database=result.path[1:],
            user=result.username,
            password=result.password,
            host=result.hostname,
            port=result.port or 5432
        )
        
        print("✅ 数据库连接成功！")
        
        # 获取数据库版本
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ PostgreSQL 版本: {version}")
        
        # 测试数据库名称
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()[0]
        print(f"✅ 当前数据库: {db_name}")
        
        # 测试用户
        cursor.execute("SELECT current_user;")
        user = cursor.fetchone()[0]
        print(f"✅ 当前用户: {user}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        return False


def test_sqlalchemy_connection():
    """测试 SQLAlchemy 连接"""
    print("\n" + "="*60)
    print("测试 2: SQLAlchemy 连接测试")
    print("="*60)
    
    try:
        engine = create_engine(DATABASE_URL, poolclass=NullPool)
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ SQLAlchemy 连接成功！")
            
            # 测试查询
            result = conn.execute(text("SELECT current_timestamp"))
            timestamp = result.fetchone()[0]
            print(f"✅ 服务器时间: {timestamp}")
            
        return True
        
    except Exception as e:
        print(f"❌ SQLAlchemy 连接失败: {str(e)}")
        return False


def test_table_structure():
    """测试数据库表结构"""
    print("\n" + "="*60)
    print("测试 3: 检查数据库表结构")
    print("="*60)
    
    try:
        from urllib.parse import urlparse
        result = urlparse(DATABASE_URL)
        
        conn = psycopg2.connect(
            database=result.path[1:],
            user=result.username,
            password=result.password,
            host=result.hostname,
            port=result.port or 5432,
            cursor_factory=RealDictCursor
        )
        
        cursor = conn.cursor()
        
        # 查询所有表
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        
        tables = cursor.fetchall()
        if tables:
            print(f"✅ 找到 {len(tables)} 个表:")
            for table in tables:
                print(f"   - {table['table_name']}")
        else:
            print("⚠️  没有找到任何表，可能需要运行初始化脚本")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 检查表结构失败: {str(e)}")
        return False


def test_crud_operations():
    """测试CRUD操作"""
    print("\n" + "="*60)
    print("测试 4: 测试基本的 CRUD 操作")
    print("="*60)
    
    try:
        from urllib.parse import urlparse
        result = urlparse(DATABASE_URL)
        
        conn = psycopg2.connect(
            database=result.path[1:],
            user=result.username,
            password=result.password,
            host=result.hostname,
            port=result.port or 5432,
            cursor_factory=RealDictCursor
        )
        
        cursor = conn.cursor()
        
        # 检查 projects 表是否存在
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'projects'
            );
        """)
        table_exists = cursor.fetchone()['exists']
        
        if not table_exists:
            print("⚠️  projects 表不存在，跳过 CRUD 测试")
            cursor.close()
            conn.close()
            return False
        
        # 创建测试项目
        test_project_id = f"test_project_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        cursor.execute("""
            INSERT INTO projects (id, name, status, novel_text)
            VALUES (%s, %s, %s, %s)
            RETURNING id, name, created_at;
        """, (test_project_id, "测试项目", "created", "这是一个测试小说内容"))
        
        created_project = cursor.fetchone()
        print(f"✅ 创建项目成功:")
        print(f"   ID: {created_project['id']}")
        print(f"   名称: {created_project['name']}")
        print(f"   创建时间: {created_project['created_at']}")
        
        # 读取项目
        cursor.execute("SELECT * FROM projects WHERE id = %s", (test_project_id,))
        project = cursor.fetchone()
        print(f"✅ 读取项目成功: {project['name']}")
        
        # 更新项目
        cursor.execute("""
            UPDATE projects 
            SET status = %s 
            WHERE id = %s
            RETURNING status, updated_at;
        """, ("in_progress", test_project_id))
        updated_project = cursor.fetchone()
        print(f"✅ 更新项目成功: 状态 = {updated_project['status']}")
        
        # 删除测试项目
        cursor.execute("DELETE FROM projects WHERE id = %s", (test_project_id,))
        print(f"✅ 删除项目成功")
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ CRUD 操作失败: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False


def print_connection_info():
    """打印连接信息"""
    print("\n" + "="*60)
    print("数据库连接信息")
    print("="*60)
    
    from urllib.parse import urlparse
    result = urlparse(DATABASE_URL)
    
    print(f"主机: {result.hostname}")
    print(f"端口: {result.port or 5432}")
    print(f"数据库: {result.path[1:]}")
    print(f"用户: {result.username}")
    print(f"密码: {'*' * len(result.password) if result.password else 'N/A'}")


def main():
    """主函数"""
    print("\n" + "🔍 " * 20)
    print("AI短剧平台 - PostgreSQL 数据库连接测试")
    print("🔍 " * 20)
    
    # 打印连接信息
    print_connection_info()
    
    # 运行所有测试
    results = []
    results.append(("基本连接", test_basic_connection()))
    results.append(("SQLAlchemy连接", test_sqlalchemy_connection()))
    results.append(("表结构检查", test_table_structure()))
    results.append(("CRUD操作", test_crud_operations()))
    
    # 打印总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 恭喜！所有测试都通过了！数据库配置正确。")
        return 0
    else:
        print("\n⚠️  部分测试失败，请检查配置和数据库状态。")
        return 1


if __name__ == "__main__":
    sys.exit(main())

