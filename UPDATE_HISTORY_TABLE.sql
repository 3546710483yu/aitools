-- 更新历史记录表，添加 'writing' 类型支持

-- 方法1：如果表中没有数据或可以临时删除数据
-- 先删除旧的枚举约束，再添加新的
ALTER TABLE history 
MODIFY COLUMN `type` ENUM('resume', 'email', 'summary', 'writing') 
NOT NULL 
COMMENT '类型';

-- 方法2：如果上述方法不行，可以使用以下步骤（适用于有数据的情况）
-- 注意：执行前请备份数据！

-- 步骤1：添加临时列
-- ALTER TABLE history ADD COLUMN type_new ENUM('resume', 'email', 'summary', 'writing') NULL COMMENT '类型';

-- 步骤2：复制数据
-- UPDATE history SET type_new = type;

-- 步骤3：删除旧列
-- ALTER TABLE history DROP COLUMN type;

-- 步骤4：重命名新列
-- ALTER TABLE history CHANGE COLUMN type_new type ENUM('resume', 'email', 'summary', 'writing') NOT NULL COMMENT '类型';

-- 步骤5：重建索引（如果有）
-- ALTER TABLE history ADD INDEX idx_type (type);

-- 验证更新
SELECT COLUMN_NAME, COLUMN_TYPE, COLUMN_COMMENT 
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_NAME = 'history' 
AND COLUMN_NAME = 'type';

