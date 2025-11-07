-- PostgreSQL schema (Baseline v1)

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  google_id TEXT NOT NULL UNIQUE,
  email TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('mediator','admin')),
  created_at TIMESTAMP NOT NULL DEFAULT now(),
  updated_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE cohorts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  code TEXT NOT NULL UNIQUE,
  description TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE students (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  cohort_id UUID NOT NULL REFERENCES cohorts(id) ON DELETE CASCADE,
  external_ref TEXT,
  active BOOLEAN NOT NULL DEFAULT true,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE instruments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  version TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','retired','draft')),
  created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE items (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  instrument_id UUID NOT NULL REFERENCES instruments(id) ON DELETE CASCADE,
  code TEXT NOT NULL,
  text TEXT NOT NULL,
  reversed BOOLEAN NOT NULL DEFAULT false,
  factor_hint TEXT,
  order_index INT,
  UNIQUE(instrument_id, code)
);

CREATE TABLE responses (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  instrument_id UUID NOT NULL REFERENCES instruments(id) ON DELETE CASCADE,
  item_id UUID NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  admin_cycle INT NOT NULL CHECK (admin_cycle >= 1),
  raw_value INT NOT NULL CHECK (raw_value BETWEEN 1 AND 5),
  responded_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_responses_student_cycle ON responses(student_id, admin_cycle);
CREATE INDEX idx_responses_instrument_cycle ON responses(instrument_id, admin_cycle);

CREATE TABLE factor_scores (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  instrument_id UUID NOT NULL REFERENCES instruments(id) ON DELETE CASCADE,
  admin_cycle INT NOT NULL,
  ac DOUBLE PRECISION,
  ce DOUBLE PRECISION,
  ro DOUBLE PRECISION,
  ae DOUBLE PRECISION,
  grasping DOUBLE PRECISION,
  transforming DOUBLE PRECISION,
  omega_ac DOUBLE PRECISION,
  omega_ce DOUBLE PRECISION,
  omega_ro DOUBLE PRECISION,
  omega_ae DOUBLE PRECISION,
  computed_at TIMESTAMP NOT NULL DEFAULT now(),
  UNIQUE(student_id, instrument_id, admin_cycle)
);
CREATE INDEX idx_factor_scores_student_cycle ON factor_scores(student_id, admin_cycle);

CREATE TABLE interventions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  assigned_by UUID NOT NULL REFERENCES users(id) ON DELETE SET NULL,
  quadrant TEXT NOT NULL CHECK (quadrant IN ('CE','RO','AC','AE')),
  axis TEXT NOT NULL CHECK (axis IN ('Grasping','Transforming')),
  sequence_index INT NOT NULL DEFAULT 0,
  assigned_at TIMESTAMP NOT NULL DEFAULT now(),
  completed_at TIMESTAMP NULL,
  duration_min INT NULL
);
CREATE INDEX idx_interventions_student ON interventions(student_id);
CREATE INDEX idx_interventions_open ON interventions(student_id) WHERE completed_at IS NULL;

CREATE TABLE rewards (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  intervention_id UUID NOT NULL REFERENCES interventions(id) ON DELETE CASCADE,
  pre_factor_score_id UUID NOT NULL REFERENCES factor_scores(id),
  post_factor_score_id UUID NOT NULL REFERENCES factor_scores(id),
  delta_ac DOUBLE PRECISION,
  delta_ce DOUBLE PRECISION,
  delta_ro DOUBLE PRECISION,
  delta_ae DOUBLE PRECISION,
  delta_grasping DOUBLE PRECISION,
  delta_transforming DOUBLE PRECISION,
  composite_reward DOUBLE PRECISION,
  computed_at TIMESTAMP NOT NULL DEFAULT now(),
  UNIQUE(intervention_id)
);
CREATE INDEX idx_rewards_student ON rewards(student_id);

CREATE TABLE bandit_events (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  action TEXT NOT NULL CHECK (action IN ('CE','RO','AC','AE')),
  context_vec JSONB NOT NULL,
  propensity DOUBLE PRECISION NOT NULL,
  predicted_reward DOUBLE PRECISION,
  observed_reward DOUBLE PRECISION,
  ts TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_bandit_events_student_ts ON bandit_events(student_id, ts);

CREATE TABLE resistance_predictions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  predicted_for_action TEXT NOT NULL CHECK (predicted_for_action IN ('CE','RO','AC','AE')),
  prob DOUBLE PRECISION NOT NULL,
  top_features JSONB,
  predicted_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_resist_student ON resistance_predictions(student_id, predicted_at DESC);

CREATE TABLE mediator_trainings (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  theme TEXT NOT NULL,
  content_md TEXT NOT NULL,
  triggered_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_mediator_trainings_student ON mediator_trainings(student_id);

CREATE TABLE notes (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id) ON DELETE CASCADE,
  intervention_id UUID NULL REFERENCES interventions(id) ON DELETE SET NULL,
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  note_md TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_notes_student ON notes(student_id);
