-- 更新 ai_video_generations 表的字段长度
ALTER TABLE ai_video_generations
MODIFY COLUMN output_url VARCHAR(500),
MODIFY COLUMN preview_image_url VARCHAR(500);
