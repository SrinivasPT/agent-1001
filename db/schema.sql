USE [grc_copilot]
GO

CREATE TABLE [dbo].[AuditLog](
	[log_id] [bigint] IDENTITY(1,1) NOT NULL,
	[timestamp] [datetime] NULL,
	[user_id] [varchar](100) NOT NULL,
	[session_id] [varchar](100) NULL,
	[conversation_id] [int] NULL,
	[action_type] [varchar](50) NOT NULL,
	[action_detail] [varchar](max) NULL,
	[agent_used] [varchar](50) NULL,
	[intent_classified] [varchar](50) NULL,
	[data_accessed] [varchar](max) NULL,
	[llm_calls] [int] NULL,
	[total_tokens] [int] NULL,
	[response_time_ms] [int] NULL,
	[success] [bit] NULL,
	[error_message] [varchar](max) NULL,
	[ip_address] [varchar](50) NULL,
	PRIMARY KEY CLUSTERED (	[log_id] ASC)
);

CREATE TABLE [dbo].[Control](
	[control_id] [varchar](20) NOT NULL,
	[control_name] [varchar](200) NOT NULL,
	[description] [varchar](max) NULL,
	[control_type] [varchar](50) NULL,
	[is_automated] [bit] NULL,
	[frequency] [varchar](50) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[control_id] ASC)
);

CREATE TABLE [dbo].[Control_MCR](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[control_id] [varchar](20) NOT NULL,
	[mcr_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_Control_MCR] UNIQUE NONCLUSTERED (	[control_id] ASC,	[mcr_id] ASC)
);

CREATE TABLE [dbo].[Control_Risk](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[control_id] [varchar](20) NOT NULL,
	[risk_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_Control_Risk] UNIQUE NONCLUSTERED (	[control_id] ASC,	[risk_id] ASC)
);

CREATE TABLE [dbo].[Conversation](
	[conversation_id] [int] IDENTITY(1,1) NOT NULL,
	[user_id] [varchar](100) NOT NULL,
	[session_id] [varchar](100) NOT NULL,
	[started_at] [datetime] NULL,
	[ended_at] [datetime] NULL,
	[last_rau_discussed] [varchar](20) NULL,
	[message_count] [int] NULL,
	[is_active] [bit] NULL,
	PRIMARY KEY CLUSTERED (	[conversation_id] ASC)
);

CREATE TABLE [dbo].[ConversationMessage](
	[message_id] [int] IDENTITY(1,1) NOT NULL,
	[conversation_id] [int] NOT NULL,
	[role] [varchar](20) NOT NULL,
	[message_text] [varchar](max) NOT NULL,
	[intent_classified] [varchar](50) NULL,
	[entities_extracted] [varchar](max) NULL,
	[retrieval_sources] [varchar](max) NULL,
	[llm_model_used] [varchar](50) NULL,
	[tokens_used] [int] NULL,
	[response_time_ms] [int] NULL,
	[user_feedback] [varchar](20) NULL,
	[feedback_comment] [varchar](max) NULL,
	[created_at] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[message_id] ASC)
);

CREATE TABLE [dbo].[EmbeddingIndex](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[entity_type] [varchar](50) NOT NULL,
	[entity_id] [varchar](100) NOT NULL,
	[chroma_collection] [varchar](100) NULL,
	[chroma_doc_id] [varchar](200) NULL,
	[source_hash] [varchar](64) NULL,
	[embedded_at] [datetime] NULL,
	[is_current] [bit] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
	CONSTRAINT [UQ_EmbeddingIndex] UNIQUE NONCLUSTERED (	[entity_type] ASC,	[entity_id] ASC,	[chroma_collection] ASC
)
);

CREATE TABLE [dbo].[MCR](
	[mcr_id] [varchar](20) NOT NULL,
	[mcr_name] [varchar](200) NOT NULL,
	[requirement] [text] NULL,
	[description] [varchar](max) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[mcr_id] ASC)
);

CREATE TABLE [dbo].[MCR_Regulation](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[mcr_id] [varchar](20) NOT NULL,
	[regulation_id] [int] NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_MCR_Regulation] UNIQUE NONCLUSTERED (	[mcr_id] ASC,	[regulation_id] ASC)
);

CREATE TABLE [dbo].[Process](
	[process_id] [varchar](20) NOT NULL,
	[process_name] [varchar](200) NOT NULL,
	[description] [varchar](max) NULL,
	[service_id] [varchar](20) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[process_id] ASC)
);

CREATE TABLE [dbo].[Process_Service](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[process_id] [varchar](20) NOT NULL,
	[service_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_Process_Service] UNIQUE NONCLUSTERED (	[process_id] ASC,	[service_id] ASC)
);

CREATE TABLE [dbo].[ProcessModel](
	[model_id] [int] IDENTITY(1,1) NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[version] [varchar](20) NULL,
	[file_path] [varchar](500) NOT NULL,
	[file_hash] [varchar](64) NULL,
	[status] [varchar](20) NULL,
	[approved_by] [varchar](100) NULL,
	[approval_date] [date] NULL,
	[last_updated] [datetime] NULL,
	[content_text] [varchar](max) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[model_id] ASC)
);

CREATE TABLE [dbo].[ProcessStep](
	[step_id] [int] IDENTITY(1,1) NOT NULL,
	[model_id] [int] NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[step_number] [int] NOT NULL,
	[step_name] [varchar](200) NULL,
	[description] [varchar](max) NULL,
	[heading_context] [varchar](200) NULL,
	[input_from_rau] [varchar](20) NULL,
	[handoff_to_rau] [varchar](20) NULL,
	[system_used] [varchar](100) NULL,
	[third_party_involved] [varchar](200) NULL,
	[control_ids] [varchar](500) NULL,
	[risk_ids] [varchar](500) NULL,
	[estimated_duration] [varchar](50) NULL,
	[sla_requirement] [varchar](100) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[step_id] ASC)
);

CREATE TABLE [dbo].[RAU](
	[rau_id] [varchar](20) NOT NULL,
	[rau_name] [varchar](200) NOT NULL,
	[business_unit] [varchar](100) NULL,
	[owner] [varchar](100) NULL,
	[description] [varchar](max) NULL,
	[criticality] [varchar](20) NULL,
	[service_name] [varchar](100) NULL,
	[created_date] [datetime] NULL,
	[updated_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[rau_id] ASC)
);

CREATE TABLE [dbo].[RAU_Control](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[control_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_RAU_Control] UNIQUE NONCLUSTERED (	[rau_id] ASC,	[control_id] ASC)
);

CREATE TABLE [dbo].[RAU_Dependency](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[source_rau_id] [varchar](20) NOT NULL,
	[target_rau_id] [varchar](20) NOT NULL,
	[relationship_type] [varchar](50) NOT NULL,
	[description] [varchar](max) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_RAU_Dependency] UNIQUE NONCLUSTERED (	[source_rau_id] ASC,	[target_rau_id] ASC,	[relationship_type] ASC
)
);

CREATE TABLE [dbo].[RAU_Process](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[process_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_RAU_Process] UNIQUE NONCLUSTERED (	[rau_id] ASC,	[process_id] ASC)
);

CREATE TABLE [dbo].[RAU_Risk](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[risk_id] [varchar](20) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_RAU_Risk] UNIQUE NONCLUSTERED (	[rau_id] ASC,	[risk_id] ASC)
);

CREATE TABLE [dbo].[RAU_ThirdParty](
	[id] [int] IDENTITY(1,1) NOT NULL,
	[rau_id] [varchar](20) NOT NULL,
	[third_party_name] [varchar](200) NOT NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[id] ASC),
 CONSTRAINT [UQ_RAU_ThirdParty] UNIQUE NONCLUSTERED (	[rau_id] ASC,	[third_party_name] ASC)
);

CREATE TABLE [dbo].[Regulation](
	[regulation_id] [int] IDENTITY(1,1) NOT NULL,
	[regulation_name] [varchar](200) NOT NULL,
	[description] [varchar](max) NULL,
	[regulator] [varchar](100) NULL,
	[effective_date] [date] NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[regulation_id] ASC),
UNIQUE NONCLUSTERED 
(
	[regulation_name] ASC
)
);

CREATE TABLE [dbo].[Risk](
	[risk_id] [varchar](20) NOT NULL,
	[risk_name] [varchar](200) NOT NULL,
	[description] [varchar](max) NULL,
	[category] [varchar](50) NULL,
	[inherent_rating] [varchar](20) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[risk_id] ASC)
);

CREATE TABLE [dbo].[Service](
	[service_id] [varchar](20) NOT NULL,
	[service_name] [varchar](200) NOT NULL,
	[description] [varchar](max) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[service_id] ASC)
);

CREATE TABLE [dbo].[ThirdParty](
	[third_party_name] [varchar](200) NOT NULL,
	[service_provided] [varchar](max) NULL,
	[criticality] [varchar](20) NULL,
	[created_date] [datetime] NULL,
	PRIMARY KEY CLUSTERED (	[third_party_name] ASC)
);

