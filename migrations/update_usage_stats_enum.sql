-- 更新 usage_stats 表的 type 枚举，添加新的类型
-- 执行时间：2024-11-13

-- 1. 先添加新的枚举值到现有的枚举类型
ALTER TYPE stats_type_enum ADD VALUE 'chat';
ALTER TYPE stats_type_enum ADD VALUE 'writing';
ALTER TYPE stats_type_enum ADD VALUE 'ai_media';

-- 2. 如果上面的命令失败（枚举类型不存在），则需要重新创建
-- 备份现有数据
CREATE TABLE usage_stats_backup AS SELECT * FROM usage_stats;

-- 删除外键约束
ALTER TABLE usage_stats DROP CONSTRAINT IF EXISTS fk_stats_user;

-- 删除现有的枚举类型
DROP TYPE IF EXISTS stats_type_enum CASCADE;

-- 重新创建枚举类型
CREATE TYPE stats_type_enum AS ENUM ('resume', 'email', 'summary', 'chat', 'writing', 'ai_media');

-- 重新创建表结构
DROP TABLE IF EXISTS usage_stats;
CREATE TABLE usage_stats (
  id bigint NOT NULL GENERATED ALWAYS AS IDENTITY,
  user_id int NULL,
  stat_date date NOT NULL,
  type stats_type_enum NOT NULL,
  sub_type varchar(50) NULL,
  count int NOT NULL DEFAULT 0,
  total_words int NOT NULL DEFAULT 0,
  total_time int NOT NULL DEFAULT 0,
  created_at timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id)
);

-- 创建索引
CREATE UNIQUE INDEX uk_user_date_type ON usage_stats(user_id, stat_date, type, sub_type);
CREATE INDEX idx_stat_date ON usage_stats(stat_date);
CREATE INDEX idx_type ON usage_stats(type);

-- 重新添加外键约束
ALTER TABLE usage_stats ADD CONSTRAINT fk_stats_user 
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

-- 恢复数据（只恢复兼容的类型）
INSERT INTO usage_stats (user_id, stat_date, type, sub_type, count, total_words, total_time, created_at, updated_at)
SELECT user_id, stat_date, type::stats_type_enum, sub_type, count, total_words, total_time, created_at, updated_at
FROM usage_stats_backup
WHERE type IN ('resume', 'email', 'summary');

-- 删除备份表
DROP TABLE usage_stats_backup;

-- 添加注释
COMMENT ON TABLE usage_stats IS '使用统计表';
COMMENT ON COLUMN usage_stats.id IS '主键';
COMMENT ON COLUMN usage_stats.user_id IS '用户ID';
COMMENT ON COLUMN usage_stats.stat_date IS '统计日期';
COMMENT ON COLUMN usage_stats.type IS '类型';
COMMENT ON COLUMN usage_stats.sub_type IS '子类型';
COMMENT ON COLUMN usage_stats.count IS '使用次数';
COMMENT ON COLUMN usage_stats.total_words IS '总字数';
COMMENT ON COLUMN usage_stats.total_time IS '总耗时(秒)';
COMMENT ON COLUMN usage_stats.created_at IS '创建时间';
COMMENT ON COLUMN usage_stats.updated_at IS '更新时间';
