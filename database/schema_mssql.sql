-- AFETNET | Mert Karakaya | Yalnızca boş test veritabanında çalıştırın.
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET ARITHABORT ON;
SET NUMERIC_ROUNDABORT OFF;
GO
CREATE TABLE disasters (
	id INTEGER NOT NULL IDENTITY, 
	title NVARCHAR(160) NOT NULL, 
	description NVARCHAR(max) NOT NULL, 
	location NVARCHAR(250) NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id)
);
GO
CREATE TABLE products (
	id INTEGER NOT NULL IDENTITY, 
	name NVARCHAR(120) NOT NULL, 
	unit NVARCHAR(120) NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_product_unit UNIQUE (name, unit)
);
GO
CREATE TABLE users (
	id INTEGER NOT NULL IDENTITY, 
	email VARCHAR(254) NOT NULL, 
	name NVARCHAR(120) NOT NULL, 
	password_hash VARCHAR(512) NOT NULL, 
	role VARCHAR(32) NOT NULL, 
	PRIMARY KEY (id)
);
GO
CREATE UNIQUE INDEX ix_users_email ON users (email);
GO
CREATE TABLE warehouses (
	id INTEGER NOT NULL IDENTITY, 
	name NVARCHAR(120) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name)
);
GO
CREATE TABLE aid_requests (
	product_id INTEGER NOT NULL, 
	id INTEGER NOT NULL IDENTITY, 
	disaster_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	item NVARCHAR(120) NOT NULL, 
	quantity INTEGER NOT NULL, 
	unit NVARCHAR(120) NOT NULL, 
	priority NVARCHAR(20) NOT NULL, 
	status NVARCHAR(32) NOT NULL, 
	created_at DATETIME NOT NULL, 
	version INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_aid_amount CHECK (quantity BETWEEN 1 AND 2000000000), 
	-- AFETT-39: aid_requests.priority = yardım talebi aciliyeti; 'kritik' dahil.
	-- priorities.level (ck_priority_band) yalnızca dusuk/orta/yuksek; iki alan ayrıdır.
	CONSTRAINT ck_aid_priority CHECK (priority IN ('dusuk','orta','yuksek','kritik')), 
	CONSTRAINT ck_aid_status CHECK (status IN ('bekliyor','onaylandi','reddedildi','karsilandi')), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
GO
CREATE INDEX ix_aid_requests_disaster_id ON aid_requests (disaster_id);
GO
CREATE INDEX ix_aid_requests_product_id ON aid_requests (product_id);
GO
CREATE INDEX ix_aid_requests_user_id ON aid_requests (user_id);
GO
CREATE TABLE priorities (
	id INTEGER NOT NULL IDENTITY, 
	disaster_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	factors NVARCHAR(500) NOT NULL, 
	score INTEGER NOT NULL, 
	level NVARCHAR(20) NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_priority_score CHECK (score BETWEEN 0 AND 100), 
	-- AFETT-39: priorities.level yalnızca dusuk/orta/yuksek; 'kritik' reddedilir.
	-- aid_requests.priority ('kritik' dahil) farklı bir alan; karıştırılmamalı.
	CONSTRAINT ck_priority_band CHECK ((score < 50 AND level='dusuk') OR (score BETWEEN 50 AND 74 AND level='orta') OR (score >= 75 AND level='yuksek')), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id), 
	FOREIGN KEY(author_id) REFERENCES users (id)
);
GO
CREATE INDEX ix_priorities_author_id ON priorities (author_id);
GO
CREATE INDEX ix_priorities_disaster_id ON priorities (disaster_id);
GO
CREATE INDEX ix_priority_event_id ON priorities (disaster_id, id);
GO
CREATE TABLE reports (
	id INTEGER NOT NULL IDENTITY, 
	description NVARCHAR(max) NOT NULL, 
	location NVARCHAR(250) NOT NULL, 
	status VARCHAR(32) NOT NULL, 
	disaster_id INTEGER NULL, 
	user_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id) ON DELETE SET NULL, 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
GO
CREATE TABLE stock_levels (
	id INTEGER NOT NULL IDENTITY, 
	warehouse_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	threshold INTEGER NOT NULL, 
	version INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_balance UNIQUE (warehouse_id, product_id), 
	CONSTRAINT ck_balance CHECK (quantity BETWEEN 0 AND 2000000000 AND threshold BETWEEN 0 AND 2000000000), 
	FOREIGN KEY(warehouse_id) REFERENCES warehouses (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
GO
CREATE INDEX ix_stock_levels_product_id ON stock_levels (product_id);
GO
CREATE INDEX ix_stock_levels_warehouse_id ON stock_levels (warehouse_id);
GO
CREATE TABLE teams (
	version INTEGER NOT NULL, 
	id INTEGER NOT NULL IDENTITY, 
	name NVARCHAR(120) NOT NULL, 
	specialty NVARCHAR(120) NOT NULL, 
	disaster_id INTEGER NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_team_names CHECK (ltrim(rtrim(name)) <> '' AND ltrim(rtrim(specialty)) <> ''), 
	UNIQUE (name), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id)
);
GO
CREATE INDEX ix_teams_disaster_id ON teams (disaster_id);
GO
CREATE TABLE event_locations (
	id INTEGER NOT NULL IDENTITY, 
	disaster_id INTEGER NULL, 
	report_id INTEGER NULL, 
	lat FLOAT NOT NULL, 
	lon FLOAT NOT NULL, 
	category NVARCHAR(120) NOT NULL, 
	day DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id) ON DELETE CASCADE, 
	FOREIGN KEY(report_id) REFERENCES reports (id) ON DELETE CASCADE
);
GO
CREATE TABLE stock_movements (
	id INTEGER NOT NULL IDENTITY, 
	stock_id INTEGER NOT NULL, 
	actor_id INTEGER NOT NULL, 
	aid_id INTEGER NULL, 
	reference NVARCHAR(100) NOT NULL, 
	kind NVARCHAR(20) NOT NULL, 
	delta INTEGER NOT NULL, 
	before_qty INTEGER NOT NULL, 
	after_qty INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_stock_arithmetic CHECK (before_qty BETWEEN 0 AND 2000000000 AND after_qty BETWEEN 0 AND 2000000000 AND delta<>0 AND after_qty-before_qty=delta), 
	CONSTRAINT ck_stock_direction CHECK ((kind='giris' AND delta>0) OR (kind='cikis' AND delta<0) OR kind='sayim' OR (kind='yardim' AND delta<0)), 
	CONSTRAINT ck_stock_aid CHECK ((aid_id IS NULL AND kind<>'yardim') OR (aid_id IS NOT NULL AND kind='yardim')), 
	FOREIGN KEY(stock_id) REFERENCES stock_levels (id), 
	FOREIGN KEY(actor_id) REFERENCES users (id), 
	FOREIGN KEY(aid_id) REFERENCES aid_requests (id), 
	UNIQUE (reference)
);
GO
CREATE INDEX ix_stock_ledger ON stock_movements (stock_id, id);
GO
CREATE INDEX ix_stock_movements_actor_id ON stock_movements (actor_id);
GO
CREATE INDEX ix_stock_movements_aid_id ON stock_movements (aid_id);
GO
CREATE INDEX ix_stock_movements_stock_id ON stock_movements (stock_id);
GO
CREATE UNIQUE INDEX uq_fulfilled_aid ON stock_movements (aid_id) WHERE aid_id IS NOT NULL;
GO
CREATE TABLE tasks (
	id INTEGER NOT NULL IDENTITY, 
	title NVARCHAR(120) NOT NULL, 
	disaster_id INTEGER NOT NULL, 
	team_id INTEGER NOT NULL, 
	assignee_id INTEGER NULL, 
	status NVARCHAR(32) NOT NULL, 
	created_at DATETIME NOT NULL, 
	started_at DATETIME NULL, 
	finished_at DATETIME NULL, 
	version INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_task_state CHECK (status IN ('atandi','devam_ediyor','tamamlandi','iptal')), 
	CONSTRAINT ck_task_times CHECK ((status='atandi' AND started_at IS NULL AND finished_at IS NULL) OR (status='devam_ediyor' AND started_at IS NOT NULL AND finished_at IS NULL) OR (status='tamamlandi' AND started_at IS NOT NULL AND finished_at IS NOT NULL) OR (status='iptal' AND finished_at IS NOT NULL)), 
	CONSTRAINT ck_task_order CHECK (finished_at IS NULL OR started_at IS NULL OR finished_at >= started_at), 
	FOREIGN KEY(disaster_id) REFERENCES disasters (id), 
	FOREIGN KEY(team_id) REFERENCES teams (id), 
	FOREIGN KEY(assignee_id) REFERENCES users (id)
);
GO
CREATE INDEX ix_tasks_assignee_id ON tasks (assignee_id);
GO
CREATE INDEX ix_tasks_disaster_id ON tasks (disaster_id);
GO
CREATE INDEX ix_tasks_team_id ON tasks (team_id);
GO
CREATE INDEX ix_team_state ON tasks (team_id, status);
GO
CREATE TABLE team_members (
	joined_at DATETIME NOT NULL, 
	team_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	PRIMARY KEY (team_id, user_id), 
	FOREIGN KEY(team_id) REFERENCES teams (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
GO
CREATE TABLE task_history (
	id INTEGER NOT NULL IDENTITY, 
	task_id INTEGER NOT NULL, 
	actor_id INTEGER NOT NULL, 
	status NVARCHAR(32) NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(task_id) REFERENCES tasks (id), 
	FOREIGN KEY(actor_id) REFERENCES users (id)
);
GO
CREATE INDEX ix_task_history_actor_id ON task_history (actor_id);
GO
CREATE INDEX ix_task_history_task_id ON task_history (task_id);
GO
