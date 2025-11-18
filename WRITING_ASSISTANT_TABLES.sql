-- 写作模板表
DROP TABLE IF EXISTS `writing_templates`;
CREATE TABLE `writing_templates`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `template_id` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模板唯一标识',
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模板名称',
  `category` enum('paper','summary','rewrite','expand','continue','remove_ai','reduce_similarity','custom') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模板类型',
  `description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '模板描述',
  `icon` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '图标',
  `prompt_template` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Prompt模板',
  `fields` json NULL COMMENT '表单字段配置',
  `examples` json NULL COMMENT '示例',
  `use_count` int NOT NULL DEFAULT 0 COMMENT '使用次数',
  `is_premium` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否VIP专属',
  `is_active` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
  `sort_order` int NOT NULL DEFAULT 0 COMMENT '排序',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_template_id`(`template_id` ASC) USING BTREE,
  INDEX `idx_category`(`category` ASC) USING BTREE,
  INDEX `idx_is_active`(`is_active` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '写作模板表' ROW_FORMAT = Dynamic;

-- 写作任务表
DROP TABLE IF EXISTS `writing_tasks`;
CREATE TABLE `writing_tasks`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` int NOT NULL COMMENT '用户ID',
  `template_id` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模板ID',
  `task_type` enum('paper','summary','rewrite','expand','continue','remove_ai','reduce_similarity','custom') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务类型',
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '任务标题',
  `input_text` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '输入内容',
  `output_text` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '输出内容',
  `parameters` json NULL COMMENT '任务参数',
  `status` enum('pending','processing','completed','failed') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending' COMMENT '状态',
  `ai_model` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT 'AI模型',
  `tokens_used` int NULL DEFAULT NULL COMMENT '消耗token数',
  `processing_time` int NULL DEFAULT NULL COMMENT '处理耗时(毫秒)',
  `error_message` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '错误信息',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_task_type`(`task_type` ASC) USING BTREE,
  INDEX `idx_status`(`status` ASC) USING BTREE,
  INDEX `idx_created_at`(`created_at` ASC) USING BTREE,
  CONSTRAINT `fk_task_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '写作任务表' ROW_FORMAT = Dynamic;

-- 句子库表
DROP TABLE IF EXISTS `sentence_library`;
CREATE TABLE `sentence_library`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `category` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '分类',
  `scene` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '使用场景',
  `sentence` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '句子内容',
  `translation` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '翻译',
  `keywords` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '关键词(逗号分隔)',
  `use_count` int NOT NULL DEFAULT 0 COMMENT '使用次数',
  `is_premium` tinyint(1) NOT NULL DEFAULT 0 COMMENT '是否VIP专属',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_category`(`category` ASC) USING BTREE,
  INDEX `idx_scene`(`scene` ASC) USING BTREE,
  FULLTEXT INDEX `ft_sentence`(`sentence`, `keywords`)
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '句子库表' ROW_FORMAT = Dynamic;

-- 用户词汇表
DROP TABLE IF EXISTS `user_glossary`;
CREATE TABLE `user_glossary`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` int NOT NULL COMMENT '用户ID',
  `word` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '词汇',
  `translation` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '翻译/释义',
  `category` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '分类',
  `example` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '例句',
  `note` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '笔记',
  `use_count` int NOT NULL DEFAULT 0 COMMENT '使用次数',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user_id`(`user_id` ASC) USING BTREE,
  INDEX `idx_category`(`category` ASC) USING BTREE,
  INDEX `idx_word`(`word` ASC) USING BTREE,
  CONSTRAINT `fk_glossary_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '用户词汇表' ROW_FORMAT = Dynamic;

-- 写作提示词表
DROP TABLE IF EXISTS `writing_prompts`;
CREATE TABLE `writing_prompts`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `prompt_key` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '提示词标识',
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '名称',
  `prompt_type` enum('paper','summary','rewrite','expand','continue','remove_ai','reduce_similarity','custom') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '类型',
  `system_prompt` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '系统提示词',
  `user_prompt_template` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户提示词模板',
  `parameters` json NULL COMMENT '参数配置',
  `version` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'v1.0' COMMENT '版本',
  `is_active` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_prompt_key`(`prompt_key` ASC) USING BTREE,
  INDEX `idx_prompt_type`(`prompt_type` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '写作提示词表' ROW_FORMAT = Dynamic;

-- 写作统计表
DROP TABLE IF EXISTS `writing_statistics`;
CREATE TABLE `writing_statistics`  (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键',
  `user_id` int NOT NULL COMMENT '用户ID',
  `stat_date` date NOT NULL COMMENT '统计日期',
  `task_type` enum('paper','summary','rewrite','expand','continue','remove_ai','reduce_similarity','custom') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务类型',
  `task_count` int NOT NULL DEFAULT 0 COMMENT '任务数量',
  `success_count` int NOT NULL DEFAULT 0 COMMENT '成功数量',
  `failed_count` int NOT NULL DEFAULT 0 COMMENT '失败数量',
  `total_words` int NOT NULL DEFAULT 0 COMMENT '总字数',
  `total_tokens` int NOT NULL DEFAULT 0 COMMENT '总token数',
  `total_time` int NOT NULL DEFAULT 0 COMMENT '总耗时(毫秒)',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_user_date_type`(`user_id` ASC, `stat_date` ASC, `task_type` ASC) USING BTREE,
  INDEX `idx_stat_date`(`stat_date` ASC) USING BTREE,
  CONSTRAINT `fk_writing_stats_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = '写作统计表' ROW_FORMAT = Dynamic;

-- AI改写配置表
DROP TABLE IF EXISTS `rewrite_configs`;
CREATE TABLE `rewrite_configs`  (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键',
  `config_key` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置标识',
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置名称',
  `rewrite_type` enum('remove_ai','reduce_similarity','polish','formal','casual') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '改写类型',
  `description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '描述',
  `strategies` json NOT NULL COMMENT '改写策略',
  `is_active` tinyint(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_config_key`(`config_key` ASC) USING BTREE,
  INDEX `idx_rewrite_type`(`rewrite_type` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci COMMENT = 'AI改写配置表' ROW_FORMAT = Dynamic;

-- 初始化写作模板数据
INSERT INTO `writing_templates` (`template_id`, `name`, `category`, `description`, `icon`, `prompt_template`, `is_premium`, `sort_order`) VALUES
('paper_assistant', '论文助手', 'paper', '帮助撰写学术论文，支持多种论文结构', '📄', '请帮我撰写一篇关于【{topic}】的{paper_type}。要求：{requirements}', 0, 1),
('remove_ai_trace', '去AI痕迹', 'remove_ai', '去除AI生成文本的痕迹，使其更自然', '🎭', '请将以下AI生成的文本改写得更加自然、人性化：\n\n{text}', 0, 2),
('reduce_similarity', '文章降重', 'reduce_similarity', '降低文章重复率，保持原意', '📉', '请对以下文本进行降重处理，保持原意但改变表达方式：\n\n{text}', 0, 3),
('find_words', '找词找句', 'custom', '根据场景找合适的词句', '🔍', '请为【{scene}】场景提供{count}个合适的{type}', 0, 4),
('expand_text', '扩写', 'expand', '扩展文本内容，丰富细节', '➕', '请将以下内容扩写{target_words}字左右，要求{style}：\n\n{text}', 0, 5),
('work_summary', '工作总结', 'summary', '生成各类工作总结', '📊', '请帮我写一份{period}的工作总结，工作内容：{content}', 0, 6),
('continue_writing', '续写', 'continue', '续写文章内容', '✍️', '请根据以下内容续写{target_words}字：\n\n{text}', 0, 7),
('custom_summary', '自定义摘要', 'custom', '根据自定义要求生成摘要', '📝', '请对以下内容生成{length}的摘要，要求{requirements}：\n\n{text}', 0, 8);

-- 初始化写作提示词
INSERT INTO `writing_prompts` (`prompt_key`, `name`, `prompt_type`, `system_prompt`, `user_prompt_template`) VALUES
('paper_assistant', '论文助手', 'paper', '你是一位专业的学术写作助手，擅长帮助用户撰写各类学术论文。', '请帮我撰写关于{topic}的{paper_type}，要求：{requirements}'),
('remove_ai_trace', '去AI痕迹', 'remove_ai', '你是一位专业的文本编辑，擅长将AI生成的文本改写得更加自然、人性化。', '请将以下文本改写，去除AI痕迹，使其更加自然流畅：\n\n{text}'),
('reduce_similarity', '文章降重', 'reduce_similarity', '你是一位专业的文本改写专家，擅长在保持原意的基础上降低文本重复率。', '请对以下文本进行降重处理：\n\n{text}'),
('expand_text', '扩写', 'expand', '你是一位专业的内容创作者，擅长扩展文本内容并丰富细节。', '请将以下内容扩写至约{target_words}字：\n\n{text}'),
('continue_writing', '续写', 'continue', '你是一位专业的创作者，擅长根据上下文进行续写。', '请根据以下内容续写约{target_words}字：\n\n{text}'),
('work_summary', '工作总结', 'summary', '你是一位专业的工作总结撰写者。', '请帮我写一份{period}的工作总结：\n\n{content}'),
('custom_summary', '自定义摘要', 'custom', '你是一位专业的摘要撰写者。', '请对以下内容生成{length}的摘要：\n\n{text}');

-- 初始化句子库数据
INSERT INTO `sentence_library` (`category`, `scene`, `sentence`, `keywords`) VALUES
('opening', 'paper', '随着科技的不断发展，...已成为当前研究的热点问题。', '开头,论文,学术'),
('opening', 'paper', '近年来，...领域取得了显著进展，然而...问题仍然存在。', '开头,论文,问题'),
('transition', 'paper', '基于上述分析，本文提出以下假设...', '过渡,假设'),
('conclusion', 'paper', '综上所述，本研究得出以下结论...', '结论,总结'),
('opening', 'summary', '本文主要探讨了...问题，通过...方法进行了深入研究。', '开头,摘要'),
('conclusion', 'summary', '研究结果表明，...对于...具有重要意义。', '结论,意义');

-- 初始化改写配置
INSERT INTO `rewrite_configs` (`config_key`, `name`, `rewrite_type`, `description`, `strategies`) VALUES
('remove_ai_basic', '基础去AI痕迹', 'remove_ai', '去除明显的AI生成特征', '{"methods": ["synonym_replacement", "sentence_restructure", "natural_expression"]}'),
('reduce_similarity_basic', '基础降重', 'reduce_similarity', '基础降重策略', '{"methods": ["paraphrase", "word_replacement", "sentence_reorder"]}');

-- AI图片生成记录表
DROP TABLE IF EXISTS `ai_image_generations`;
CREATE TABLE `ai_image_generations` (
  `id` INT AUTO_INCREMENT COMMENT '主键ID',
  `user_id` INT NOT NULL COMMENT '用户ID',
  `prompt` TEXT NOT NULL COMMENT '生成图片的用户提示词',
  `negative_prompt` TEXT NULL COMMENT '负面提示词（可选）',
  `style` VARCHAR(50) NULL COMMENT '图片风格（例如：卡通、写实、油画等）',
  `aspect_ratio` VARCHAR(20) NULL COMMENT '图片宽高比（例如：1:1, 16:9, 9:16）',
  `resolution` VARCHAR(20) NULL COMMENT '图片分辨率（例如：512x512, 1024x1024）',
  `num_images` INT NOT NULL DEFAULT 1 COMMENT '生成图片数量',
  `model_used` VARCHAR(100) NOT NULL COMMENT '使用的AI模型名称',
  `status` ENUM('pending', 'processing', 'completed', 'failed') NOT NULL DEFAULT 'pending' COMMENT '生成状态',
  `output_urls` JSON NULL COMMENT '生成的图片URL列表（JSON数组）',
  `cost_tokens` INT NULL COMMENT '消耗的Token数量',
  `cost_amount` DECIMAL(10, 4) NULL COMMENT '生成消耗的费用',
  `error_message` TEXT NULL COMMENT '错误信息',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_status` (`status`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI图片生成记录表';

-- AI视频生成记录表
DROP TABLE IF EXISTS `ai_video_generations`;
CREATE TABLE `ai_video_generations` (
  `id` INT AUTO_INCREMENT COMMENT '主键ID',
  `user_id` INT NOT NULL COMMENT '用户ID',
  `prompt` TEXT NOT NULL COMMENT '生成视频的用户提示词',
  `style` VARCHAR(50) NULL COMMENT '视频风格（例如：动画、真实、Vlog）',
  `duration_seconds` INT NULL COMMENT '视频时长（秒）',
  `frame_rate` INT NULL COMMENT '帧率',
  `model_used` VARCHAR(100) NOT NULL COMMENT '使用的AI模型名称',
  `status` ENUM('pending', 'processing', 'completed', 'failed') NOT NULL DEFAULT 'pending' COMMENT '生成状态',
  `output_url` VARCHAR(255) NULL COMMENT '生成的视频URL',
  `preview_image_url` VARCHAR(255) NULL COMMENT '视频预览图URL',
  `cost_tokens` INT NULL COMMENT '消耗的Token数量',
  `cost_amount` DECIMAL(10, 4) NULL COMMENT '生成消耗的费用',
  `error_message` TEXT NULL COMMENT '错误信息',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_status` (`status`),
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI视频生成记录表';

