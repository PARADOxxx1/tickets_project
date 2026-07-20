CREATE TABLE public.employees (
	keyid serial4 NOT NULL,
	fio varchar(255) NOT NULL,
	dep varchar(255) NOT NULL,
	spec varchar(255) NOT NULL,
	CONSTRAINT employees_pkey PRIMARY KEY (keyid)
);

CREATE TABLE public.tickets (
	keyid bigserial NOT NULL,
	num int8 NOT NULL,
	startdat date DEFAULT CURRENT_DATE NOT NULL,
	authorid int8 NOT NULL,
	execid int8 NOT NULL,
	description text NULL,
	enddat date NOT NULL,
	state varchar(20) NOT NULL,
	CONSTRAINT tickets_num_key UNIQUE (num),
	CONSTRAINT tickets_pkey PRIMARY KEY (keyid),
	CONSTRAINT tickets_state_check CHECK (((state)::text = ANY ((ARRAY['Новая'::character varying, 'В работе'::character varying, 'Выполнена'::character varying])::text[]))),
	CONSTRAINT tickets_authorid_fkey FOREIGN KEY (authorid) REFERENCES public.employees(keyid) ON DELETE RESTRICT,
	CONSTRAINT tickets_execid_fkey FOREIGN KEY (execid) REFERENCES public.employees(keyid) ON DELETE RESTRICT
);

CREATE INDEX idx_tickets_authorid ON public.tickets USING btree (authorid);
CREATE INDEX idx_tickets_enddat ON public.tickets USING btree (enddat);
CREATE INDEX idx_tickets_enddat_state ON public.tickets USING btree (enddat, state);
CREATE INDEX idx_tickets_exec_enddat_state ON public.tickets USING btree (execid, enddat, state);
CREATE INDEX idx_tickets_execid ON public.tickets USING btree (execid);
CREATE INDEX idx_tickets_startdat ON public.tickets USING btree (startdat);
CREATE INDEX idx_tickets_state ON public.tickets USING btree (state);
CREATE INDEX idx_tickets_state_exec ON public.tickets USING btree (state, execid);
CREATE INDEX idx_employees_dep ON public.employees USING btree (dep);