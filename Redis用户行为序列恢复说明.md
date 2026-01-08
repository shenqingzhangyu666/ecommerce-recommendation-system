# Redis 用户行为序列恢复说明

## 📋 修改概述

本次修改恢复了 Redis 作为用户行为序列的临时存储层，用于 GRU4Rec 推荐模型的输入。

## 🔧 修改的文件

### 1. `apps/common/utils.py`
**修改内容：**
- 修改 `record_user_behavior()` 函数中的 Redis 存储逻辑
- **变更前**：存储 JSON 格式的复杂对象 `{product_id, behavior_type, timestamp}`
- **变更后**：存储简单的商品ID列表 `[34, 102, 56, 78]`

**具体改动：**
```python
# 旧代码
behavior_key = f'behavior:{user_id}'
behavior_data = {
    'product_id': product_id,
    'behavior_type': behavior_type,
    'timestamp': str(timezone.now()),
}
redis_client.lpush(behavior_key, json.dumps(behavior_data))

# 新代码
behavior_key = f'user_behavior_{user_id}'
redis_client.lpush(behavior_key, product_id)  # 直接存储商品ID
redis_client.ltrim(behavior_key, 0, 49)  # 只保留最近50条
```

**Redis 数据结构：**
- **Key**: `user_behavior_{user_id}` (例如: `user_behavior_12`)
- **Type**: List
- **Value**: `[34, 102, 56, 78]` (商品ID列表，最新的在前面)
- **长度限制**: 最多50条（GRU4Rec序列长度）
- **过期时间**: 7天

---

### 2. `ml_models/gru4rec/predict.py`
**修改内容：**
- 修改 `predict()` 方法，优先从 Redis 获取用户行为序列
- 如果 Redis 中没有数据，则从数据库获取（向后兼容）

**具体改动：**
```python
# 新增：优先从Redis获取
redis_client = get_redis_client()
if redis_client:
    behavior_key = f'user_behavior_{user_id}'
    redis_sequence = redis_client.lrange(behavior_key, 0, -1)
    if redis_sequence:
        sequence = [int(pid) for pid in redis_sequence]

# 降级：如果Redis中没有，从数据库获取
if not sequence:
    behaviors = UserBehaviorLog.objects.filter(user_id=user_id)...
    sequence = [b.product_id for b in reversed(behaviors)]
```

---

## 📊 Redis 数据结构规范

### Key 命名规范
```
user_behavior_{user_id}
```
- 示例：`user_behavior_12` (用户ID为12)

### Value 格式
```
List: [product_id1, product_id2, product_id3, ...]
```
- 类型：Redis List
- 内容：商品ID列表（整数）
- 顺序：最新的行为在列表头部（lpush）
- 长度：最多50条（使用 ltrim 限制）

### 示例数据
```redis
> LRANGE user_behavior_12 0 -1
1) "78"   # 最新浏览的商品
2) "56"
3) "102"
4) "34"   # 最早浏览的商品（50条以内）
```

---

## 🔄 数据流程

### 1. 行为记录流程
```
用户浏览商品详情页
    ↓
UserBehaviorMiddleware 捕获
    ↓
record_user_behavior() 调用
    ↓
保存到数据库 (UserBehaviorLog)
    ↓
保存到Redis (user_behavior_{user_id})
    ↓
lpush 添加到列表头部
ltrim 限制最多50条
```

### 2. 推荐生成流程
```
用户请求推荐
    ↓
GRU4RecPredictor.predict()
    ↓
优先从Redis获取行为序列
    ↓
如果Redis有数据 → 使用Redis数据
如果Redis无数据 → 从数据库获取（降级）
    ↓
准备序列数据 → GRU4Rec模型预测
```

---

## ✅ 功能特点

1. **双重存储**：
   - 数据库：永久存储，用于历史分析
   - Redis：临时存储，用于实时推荐

2. **性能优化**：
   - Redis 读取速度快，适合实时推荐
   - 减少数据库查询压力

3. **向后兼容**：
   - 如果 Redis 不可用，自动降级到数据库
   - 不影响现有功能

4. **数据规范**：
   - 统一的数据结构（商品ID列表）
   - 便于 GRU4Rec 模型处理

---

## 🧪 验证方法

### 1. 检查 Redis 数据
```python
import redis
r = redis.Redis(host='127.0.0.1', port=6379, db=0, decode_responses=True)
sequence = r.lrange('user_behavior_12', 0, -1)
print(sequence)  # ['78', '56', '102', '34']
```

### 2. 测试行为记录
1. 登录系统
2. 浏览几个商品详情页
3. 检查 Redis 中是否生成 `user_behavior_{user_id}` key
4. 验证序列是否正确

### 3. 测试推荐功能
1. 确保 Redis 中有用户行为序列
2. 访问推荐页面
3. 验证推荐结果是否正常

---

## ⚠️ 注意事项

1. **Redis 连接**：
   - 确保 Redis 服务运行
   - 如果 Redis 不可用，系统会自动降级到数据库

2. **数据一致性**：
   - Redis 是临时存储，数据库是永久存储
   - Redis 数据可能因过期而丢失，但不影响数据库

3. **序列长度**：
   - 限制为50条，符合 GRU4Rec 模型输入要求
   - 超过50条会自动截断

4. **用户ID**：
   - 只有已登录用户的行为才会存储到 Redis
   - 匿名用户的行为只存储到数据库

---

## 📝 修改总结

| 文件 | 修改类型 | 说明 |
|------|---------|------|
| `apps/common/utils.py` | 修改函数 | 规范 Redis 存储格式为商品ID列表 |
| `ml_models/gru4rec/predict.py` | 修改函数 | 优先从 Redis 读取行为序列 |

**修改原则**：
- ✅ 最小修改（只改2个文件）
- ✅ 不修改数据库结构
- ✅ 不重构现有推荐逻辑
- ✅ 向后兼容（Redis不可用时降级）

---

**修改完成时间**：2025-01-XX

