-- 创建数据库
CREATE DATABASE IF NOT EXISTS smart_water CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE smart_water;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role INT DEFAULT 0 COMMENT '0:普通用户 1:管理员',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 对话表
CREATE TABLE IF NOT EXISTS dialogs (
    dialog_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    content TEXT NOT NULL COMMENT '多轮对话内容 JSON',
    context TEXT COMMENT '上下文信息',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='对话表';

-- 知识库表
CREATE TABLE IF NOT EXISTS knowledge (
    know_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    type VARCHAR(50) COMMENT '规范/案例/数据',
    content TEXT NOT NULL,
    status INT DEFAULT 1 COMMENT '0:草稿 1:已发布',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_type (type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库表';

-- 方案会话表 - 用于多轮方案生成
CREATE TABLE IF NOT EXISTS scheme_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    scheme_type VARCHAR(50) COMMENT '方案类型：灌溉/供水/水库/排水',
    status VARCHAR(20) DEFAULT 'collecting' COMMENT '状态：collecting/outline_confirming/generating/completed',
    current_stage INT DEFAULT 1 COMMENT '当前阶段：1-类型识别 2-参数收集 3-大纲确认 4-内容生成 5-评审修改 6-定稿',
    title VARCHAR(200) COMMENT '方案标题',
    outline TEXT COMMENT '方案大纲 JSON',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案会话表';

-- 方案参数表
CREATE TABLE IF NOT EXISTS scheme_parameters (
    param_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    param_name VARCHAR(100) NOT NULL COMMENT '参数名',
    param_value TEXT COMMENT '参数值',
    param_unit VARCHAR(20) COMMENT '单位',
    is_confirmed TINYINT(1) DEFAULT 0 COMMENT '是否已确认',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE CASCADE,
    INDEX idx_session_id (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案参数表';

-- 方案表
CREATE TABLE IF NOT EXISTS schemes (
    scheme_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT COMMENT '关联会话 ID',
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    version INT DEFAULT 1 COMMENT '版本号',
    is_final INT DEFAULT 0 COMMENT '是否最终版 0:否 1:是',
    status INT DEFAULT 0 COMMENT '0:草稿 1:已完成',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES scheme_sessions(session_id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='方案表';

-- 操作日志表
CREATE TABLE IF NOT EXISTS logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    operation VARCHAR(100) NOT NULL,
    result INT COMMENT '0:失败 1:成功',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_create_time (create_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='操作日志表';

-- 插入默认管理员账号 (用户名：admin, 密码：admin123)
INSERT INTO users (username, password, role) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqVqN4XVGK', 1);

-- 插入示例知识
INSERT INTO knowledge (title, type, content, status) VALUES
('农田灌溉工程技术规范', '规范', '农田灌溉工程应遵循节水、高效、生态的原则。设计时需考虑：1.水源条件 2.土壤类型 3.作物需水规律 4.灌溉方式选择（滴灌、喷灌、渠道灌溉）5.输配水系统设计', 1),
('小型水库设计要点', '案例', '小型水库设计包括：坝址选择、坝型确定、防洪标准、库容计算、溢洪道设计、放水设施等。需满足《水利水电工程等级划分及洪水标准》要求。', 1),
('供水工程水质标准', '数据', '生活饮用水水质应符合 GB 5749 标准。主要指标：浊度≤1NTU、pH 值 6.5-8.5、总硬度≤450mg/L、细菌总数≤100CFU/mL 等。', 1);
