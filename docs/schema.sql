-- =====================================================================
-- Skema database HSE K3 Digital (PostgreSQL 16)
-- Dihasilkan otomatis dari migrasi Django (pg_dump --schema-only).
-- Sumber kebenaran tetap di backend/apps/*/models.py; file ini untuk referensi
-- DBA / auditor. Jangan jalankan manual, gunakan: python manage.py migrate
-- =====================================================================
-- Name: accounts_sertifikasi; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.accounts_sertifikasi (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nama character varying(150) NOT NULL,
    nomor character varying(100) NOT NULL,
    penerbit character varying(150) NOT NULL,
    berlaku_sampai date,
    file character varying(100),
    user_id uuid NOT NULL
);

-- Name: accounts_user; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.accounts_user (
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean NOT NULL,
    username character varying(150) NOT NULL,
    first_name character varying(150) NOT NULL,
    last_name character varying(150) NOT NULL,
    email character varying(254) NOT NULL,
    is_staff boolean NOT NULL,
    is_active boolean NOT NULL,
    date_joined timestamp with time zone NOT NULL,
    id uuid NOT NULL,
    role character varying(20) NOT NULL,
    nik_karyawan character varying(30) NOT NULL,
    departemen character varying(100) NOT NULL,
    jabatan character varying(100) NOT NULL,
    no_hp character varying(20) NOT NULL,
    fcm_token character varying(255) NOT NULL,
    updated_at timestamp with time zone NOT NULL
);

-- Name: capa_correctiveaction; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.capa_correctiveaction (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nomor character varying(30) NOT NULL,
    sumber_tipe character varying(10) NOT NULL,
    judul character varying(200) NOT NULL,
    tindakan text NOT NULL,
    jenis character varying(10) NOT NULL,
    prioritas character varying(10) NOT NULL,
    tenggat date NOT NULL,
    status character varying(15) NOT NULL,
    bukti character varying(100),
    catatan_penyelesaian text NOT NULL,
    selesai_pada timestamp with time zone,
    diverifikasi_pada timestamp with time zone,
    dibuat_oleh_id uuid,
    diverifikasi_oleh_id uuid,
    incident_id uuid,
    inspection_id uuid,
    pic_id uuid NOT NULL
);

-- Name: dashboard_manhours; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.dashboard_manhours (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    periode date NOT NULL,
    jumlah_pekerja integer NOT NULL,
    total_jam integer NOT NULL,
    catatan character varying(200) NOT NULL,
    CONSTRAINT dashboard_manhours_jumlah_pekerja_check CHECK ((jumlah_pekerja >= 0)),
    CONSTRAINT dashboard_manhours_total_jam_check CHECK ((total_jam >= 0))
);

-- Name: emergency_sosalert; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.emergency_sosalert (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    sumber character varying(10) NOT NULL,
    jenis character varying(15) NOT NULL,
    pesan text NOT NULL,
    lokasi character varying(200) NOT NULL,
    latitude numeric(10,7),
    longitude numeric(10,7),
    status character varying(15) NOT NULL,
    ditangani_pada timestamp with time zone,
    selesai_pada timestamp with time zone,
    catatan_penanganan text NOT NULL,
    device_id uuid,
    ditangani_oleh_id uuid,
    incident_id uuid,
    pelapor_id uuid
);

-- Name: incidents_incident; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.incidents_incident (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nomor character varying(30) NOT NULL,
    kategori character varying(20) NOT NULL,
    tingkat_keparahan character varying(10) NOT NULL,
    judul character varying(200) NOT NULL,
    deskripsi text NOT NULL,
    lokasi character varying(200) NOT NULL,
    latitude numeric(10,7),
    longitude numeric(10,7),
    waktu_kejadian timestamp with time zone NOT NULL,
    status character varying(15) NOT NULL,
    nama_korban character varying(150) NOT NULL,
    hari_hilang integer NOT NULL,
    diverifikasi_pada timestamp with time zone,
    catatan_verifikasi text NOT NULL,
    akar_masalah text NOT NULL,
    diverifikasi_oleh_id uuid,
    pelapor_id uuid NOT NULL,
    CONSTRAINT incidents_incident_hari_hilang_check CHECK ((hari_hilang >= 0))
);

-- Name: incidents_incidentlog; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.incidents_incidentlog (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    dari_status character varying(15) NOT NULL,
    ke_status character varying(15) NOT NULL,
    catatan text NOT NULL,
    incident_id uuid NOT NULL,
    oleh_id uuid
);

-- Name: incidents_incidentphoto; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.incidents_incidentphoto (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    file character varying(100) NOT NULL,
    keterangan character varying(200) NOT NULL,
    incident_id uuid NOT NULL
);

-- Name: inspections_checklisttemplate; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.inspections_checklisttemplate (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nama character varying(150) NOT NULL,
    tipe character varying(20) NOT NULL,
    items jsonb NOT NULL,
    aktif boolean NOT NULL
);

-- Name: inspections_inspection; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.inspections_inspection (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nomor character varying(30) NOT NULL,
    tipe character varying(20) NOT NULL,
    lokasi character varying(200) NOT NULL,
    latitude numeric(10,7),
    longitude numeric(10,7),
    tanggal timestamp with time zone NOT NULL,
    checklist_json jsonb NOT NULL,
    skor numeric(5,1) NOT NULL,
    jumlah_temuan integer NOT NULL,
    catatan text NOT NULL,
    buat_capa_otomatis boolean NOT NULL,
    incident_id uuid,
    inspektur_id uuid NOT NULL,
    template_id uuid,
    CONSTRAINT inspections_inspection_jumlah_temuan_check CHECK ((jumlah_temuan >= 0))
);

-- Name: inspections_inspectionphoto; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.inspections_inspectionphoto (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    file character varying(100) NOT NULL,
    item_index integer,
    keterangan character varying(200) NOT NULL,
    inspection_id uuid NOT NULL
);

-- Name: iot_device; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.iot_device (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    device_id character varying(64) NOT NULL,
    nama character varying(150) NOT NULL,
    lokasi character varying(200) NOT NULL,
    latitude numeric(10,7),
    longitude numeric(10,7),
    api_key character varying(64) NOT NULL,
    aktif boolean NOT NULL,
    terakhir_kirim timestamp with time zone
);

-- Name: iot_sensorreading; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.iot_sensorreading (
    id bigint NOT NULL,
    parameter character varying(20) NOT NULL,
    nilai double precision NOT NULL,
    satuan character varying(10) NOT NULL,
    status character varying(10) NOT NULL,
    waktu timestamp with time zone NOT NULL,
    device_id uuid NOT NULL
);

-- Name: iot_sensorreading_id_seq; Type: SEQUENCE; Schema: public; Owner: -
ALTER TABLE public.iot_sensorreading ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.iot_sensorreading_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);

-- Name: notifications_notification; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.notifications_notification (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    kanal character varying(10) NOT NULL,
    judul character varying(200) NOT NULL,
    pesan text NOT NULL,
    prioritas character varying(10) NOT NULL,
    status character varying(10) NOT NULL,
    error text NOT NULL,
    dibaca boolean NOT NULL,
    terkait_tipe character varying(30) NOT NULL,
    terkait_id character varying(64) NOT NULL,
    penerima_id uuid NOT NULL
);

-- Name: ptw_permittowork; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.ptw_permittowork (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    nomor character varying(30) NOT NULL,
    jenis_pekerjaan character varying(20) NOT NULL,
    judul character varying(200) NOT NULL,
    deskripsi text NOT NULL,
    lokasi character varying(200) NOT NULL,
    latitude numeric(10,7),
    longitude numeric(10,7),
    mulai timestamp with time zone NOT NULL,
    selesai timestamp with time zone NOT NULL,
    jumlah_pekerja integer NOT NULL,
    kontraktor character varying(150) NOT NULL,
    bahaya jsonb NOT NULL,
    pengendalian jsonb NOT NULL,
    apd jsonb NOT NULL,
    status character varying(20) NOT NULL,
    ditutup_pada timestamp with time zone,
    catatan_penutupan text NOT NULL,
    pemohon_id uuid NOT NULL,
    CONSTRAINT ptw_permittowork_jumlah_pekerja_check CHECK ((jumlah_pekerja >= 0))
);

-- Name: ptw_ptwapproval; Type: TABLE; Schema: public; Owner: -
CREATE TABLE public.ptw_ptwapproval (
    id uuid NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    tahap character varying(10) NOT NULL,
    keputusan character varying(10) NOT NULL,
    catatan text NOT NULL,
    approver_id uuid NOT NULL,
    ptw_id uuid NOT NULL
);

-- Name: accounts_sertifikasi_created_at_69121c8c; Type: INDEX; Schema: public; Owner: -
CREATE INDEX accounts_sertifikasi_created_at_69121c8c ON public.accounts_sertifikasi USING btree (created_at);

-- Name: accounts_sertifikasi_updated_at_a5c78e8d; Type: INDEX; Schema: public; Owner: -
CREATE INDEX accounts_sertifikasi_updated_at_a5c78e8d ON public.accounts_sertifikasi USING btree (updated_at);

-- Name: accounts_sertifikasi_user_id_0a9b5985; Type: INDEX; Schema: public; Owner: -
CREATE INDEX accounts_sertifikasi_user_id_0a9b5985 ON public.accounts_sertifikasi USING btree (user_id);

-- Name: accounts_user_username_6088629e_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX accounts_user_username_6088629e_like ON public.accounts_user USING btree (username varchar_pattern_ops);

-- Name: capa_correctiveaction_created_at_bdf9d1b6; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_created_at_bdf9d1b6 ON public.capa_correctiveaction USING btree (created_at);

-- Name: capa_correctiveaction_dibuat_oleh_id_444efaf8; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_dibuat_oleh_id_444efaf8 ON public.capa_correctiveaction USING btree (dibuat_oleh_id);

-- Name: capa_correctiveaction_diverifikasi_oleh_id_f5eff3f3; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_diverifikasi_oleh_id_f5eff3f3 ON public.capa_correctiveaction USING btree (diverifikasi_oleh_id);

-- Name: capa_correctiveaction_incident_id_b8b75f38; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_incident_id_b8b75f38 ON public.capa_correctiveaction USING btree (incident_id);

-- Name: capa_correctiveaction_inspection_id_0d4f12b7; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_inspection_id_0d4f12b7 ON public.capa_correctiveaction USING btree (inspection_id);

-- Name: capa_correctiveaction_nomor_a27389c3_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_nomor_a27389c3_like ON public.capa_correctiveaction USING btree (nomor varchar_pattern_ops);

-- Name: capa_correctiveaction_pic_id_29d431cd; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_pic_id_29d431cd ON public.capa_correctiveaction USING btree (pic_id);

-- Name: capa_correctiveaction_status_b4e5d3bd; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_status_b4e5d3bd ON public.capa_correctiveaction USING btree (status);

-- Name: capa_correctiveaction_status_b4e5d3bd_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_status_b4e5d3bd_like ON public.capa_correctiveaction USING btree (status varchar_pattern_ops);

-- Name: capa_correctiveaction_tenggat_a57c4603; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_tenggat_a57c4603 ON public.capa_correctiveaction USING btree (tenggat);

-- Name: capa_correctiveaction_updated_at_a9b304cb; Type: INDEX; Schema: public; Owner: -
CREATE INDEX capa_correctiveaction_updated_at_a9b304cb ON public.capa_correctiveaction USING btree (updated_at);

-- Name: dashboard_manhours_created_at_cc367eaa; Type: INDEX; Schema: public; Owner: -
CREATE INDEX dashboard_manhours_created_at_cc367eaa ON public.dashboard_manhours USING btree (created_at);

-- Name: dashboard_manhours_updated_at_90cdfb4a; Type: INDEX; Schema: public; Owner: -
CREATE INDEX dashboard_manhours_updated_at_90cdfb4a ON public.dashboard_manhours USING btree (updated_at);

-- Name: emergency_sosalert_created_at_b16f0b46; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_created_at_b16f0b46 ON public.emergency_sosalert USING btree (created_at);

-- Name: emergency_sosalert_device_id_85381551; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_device_id_85381551 ON public.emergency_sosalert USING btree (device_id);

-- Name: emergency_sosalert_ditangani_oleh_id_6ea174fe; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_ditangani_oleh_id_6ea174fe ON public.emergency_sosalert USING btree (ditangani_oleh_id);

-- Name: emergency_sosalert_incident_id_515d19e7; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_incident_id_515d19e7 ON public.emergency_sosalert USING btree (incident_id);

-- Name: emergency_sosalert_pelapor_id_5951e0b6; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_pelapor_id_5951e0b6 ON public.emergency_sosalert USING btree (pelapor_id);

-- Name: emergency_sosalert_status_95fdc14b; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_status_95fdc14b ON public.emergency_sosalert USING btree (status);

-- Name: emergency_sosalert_status_95fdc14b_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_status_95fdc14b_like ON public.emergency_sosalert USING btree (status varchar_pattern_ops);

-- Name: emergency_sosalert_updated_at_8d4e1ed9; Type: INDEX; Schema: public; Owner: -
CREATE INDEX emergency_sosalert_updated_at_8d4e1ed9 ON public.emergency_sosalert USING btree (updated_at);

-- Name: incidents_incident_created_at_cf5e1cd8; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_created_at_cf5e1cd8 ON public.incidents_incident USING btree (created_at);

-- Name: incidents_incident_diverifikasi_oleh_id_eb1f5259; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_diverifikasi_oleh_id_eb1f5259 ON public.incidents_incident USING btree (diverifikasi_oleh_id);

-- Name: incidents_incident_kategori_6095a750; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_kategori_6095a750 ON public.incidents_incident USING btree (kategori);

-- Name: incidents_incident_kategori_6095a750_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_kategori_6095a750_like ON public.incidents_incident USING btree (kategori varchar_pattern_ops);

-- Name: incidents_incident_nomor_08149ad6_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_nomor_08149ad6_like ON public.incidents_incident USING btree (nomor varchar_pattern_ops);

-- Name: incidents_incident_pelapor_id_7e29010e; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_pelapor_id_7e29010e ON public.incidents_incident USING btree (pelapor_id);

-- Name: incidents_incident_status_4ce5780f; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_status_4ce5780f ON public.incidents_incident USING btree (status);

-- Name: incidents_incident_status_4ce5780f_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_status_4ce5780f_like ON public.incidents_incident USING btree (status varchar_pattern_ops);

-- Name: incidents_incident_updated_at_e6eddb12; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_updated_at_e6eddb12 ON public.incidents_incident USING btree (updated_at);

-- Name: incidents_incident_waktu_kejadian_e24b32bb; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incident_waktu_kejadian_e24b32bb ON public.incidents_incident USING btree (waktu_kejadian);

-- Name: incidents_incidentlog_created_at_a7fe2b06; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentlog_created_at_a7fe2b06 ON public.incidents_incidentlog USING btree (created_at);

-- Name: incidents_incidentlog_incident_id_f0dd007d; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentlog_incident_id_f0dd007d ON public.incidents_incidentlog USING btree (incident_id);

-- Name: incidents_incidentlog_oleh_id_b56f4bd5; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentlog_oleh_id_b56f4bd5 ON public.incidents_incidentlog USING btree (oleh_id);

-- Name: incidents_incidentlog_updated_at_4ab14b81; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentlog_updated_at_4ab14b81 ON public.incidents_incidentlog USING btree (updated_at);

-- Name: incidents_incidentphoto_created_at_3c83eca4; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentphoto_created_at_3c83eca4 ON public.incidents_incidentphoto USING btree (created_at);

-- Name: incidents_incidentphoto_incident_id_b396db11; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentphoto_incident_id_b396db11 ON public.incidents_incidentphoto USING btree (incident_id);

-- Name: incidents_incidentphoto_updated_at_dc770742; Type: INDEX; Schema: public; Owner: -
CREATE INDEX incidents_incidentphoto_updated_at_dc770742 ON public.incidents_incidentphoto USING btree (updated_at);

-- Name: inspections_checklisttemplate_created_at_39838daf; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_checklisttemplate_created_at_39838daf ON public.inspections_checklisttemplate USING btree (created_at);

-- Name: inspections_checklisttemplate_updated_at_e9185e85; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_checklisttemplate_updated_at_e9185e85 ON public.inspections_checklisttemplate USING btree (updated_at);

-- Name: inspections_inspection_created_at_4ff9ff61; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_created_at_4ff9ff61 ON public.inspections_inspection USING btree (created_at);

-- Name: inspections_inspection_incident_id_6ef3b676; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_incident_id_6ef3b676 ON public.inspections_inspection USING btree (incident_id);

-- Name: inspections_inspection_inspektur_id_f3c6620c; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_inspektur_id_f3c6620c ON public.inspections_inspection USING btree (inspektur_id);

-- Name: inspections_inspection_nomor_b7ca436e_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_nomor_b7ca436e_like ON public.inspections_inspection USING btree (nomor varchar_pattern_ops);

-- Name: inspections_inspection_tanggal_3570dc66; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_tanggal_3570dc66 ON public.inspections_inspection USING btree (tanggal);

-- Name: inspections_inspection_template_id_b997db4f; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_template_id_b997db4f ON public.inspections_inspection USING btree (template_id);

-- Name: inspections_inspection_tipe_ec84ef1b; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_tipe_ec84ef1b ON public.inspections_inspection USING btree (tipe);

-- Name: inspections_inspection_tipe_ec84ef1b_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_tipe_ec84ef1b_like ON public.inspections_inspection USING btree (tipe varchar_pattern_ops);

-- Name: inspections_inspection_updated_at_3d6ab352; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspection_updated_at_3d6ab352 ON public.inspections_inspection USING btree (updated_at);

-- Name: inspections_inspectionphoto_created_at_325c9079; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspectionphoto_created_at_325c9079 ON public.inspections_inspectionphoto USING btree (created_at);

-- Name: inspections_inspectionphoto_inspection_id_401443a4; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspectionphoto_inspection_id_401443a4 ON public.inspections_inspectionphoto USING btree (inspection_id);

-- Name: inspections_inspectionphoto_updated_at_4120961a; Type: INDEX; Schema: public; Owner: -
CREATE INDEX inspections_inspectionphoto_updated_at_4120961a ON public.inspections_inspectionphoto USING btree (updated_at);

-- Name: iot_device_api_key_ce33b1ba_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_device_api_key_ce33b1ba_like ON public.iot_device USING btree (api_key varchar_pattern_ops);

-- Name: iot_device_created_at_d6f5cbfc; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_device_created_at_d6f5cbfc ON public.iot_device USING btree (created_at);

-- Name: iot_device_device_id_1d793792_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_device_device_id_1d793792_like ON public.iot_device USING btree (device_id varchar_pattern_ops);

-- Name: iot_device_updated_at_1c76f6f9; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_device_updated_at_1c76f6f9 ON public.iot_device USING btree (updated_at);

-- Name: iot_sensorr_device__2e7dd2_idx; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorr_device__2e7dd2_idx ON public.iot_sensorreading USING btree (device_id, parameter, waktu DESC);

-- Name: iot_sensorreading_device_id_934fc7f7; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_device_id_934fc7f7 ON public.iot_sensorreading USING btree (device_id);

-- Name: iot_sensorreading_parameter_2b8c31da; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_parameter_2b8c31da ON public.iot_sensorreading USING btree (parameter);

-- Name: iot_sensorreading_parameter_2b8c31da_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_parameter_2b8c31da_like ON public.iot_sensorreading USING btree (parameter varchar_pattern_ops);

-- Name: iot_sensorreading_status_a9d859bc; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_status_a9d859bc ON public.iot_sensorreading USING btree (status);

-- Name: iot_sensorreading_status_a9d859bc_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_status_a9d859bc_like ON public.iot_sensorreading USING btree (status varchar_pattern_ops);

-- Name: iot_sensorreading_waktu_482a1ce6; Type: INDEX; Schema: public; Owner: -
CREATE INDEX iot_sensorreading_waktu_482a1ce6 ON public.iot_sensorreading USING btree (waktu);

-- Name: notifications_notification_created_at_10160fdd; Type: INDEX; Schema: public; Owner: -
CREATE INDEX notifications_notification_created_at_10160fdd ON public.notifications_notification USING btree (created_at);

-- Name: notifications_notification_penerima_id_ab18a7f5; Type: INDEX; Schema: public; Owner: -
CREATE INDEX notifications_notification_penerima_id_ab18a7f5 ON public.notifications_notification USING btree (penerima_id);

-- Name: notifications_notification_updated_at_f00a2735; Type: INDEX; Schema: public; Owner: -
CREATE INDEX notifications_notification_updated_at_f00a2735 ON public.notifications_notification USING btree (updated_at);

-- Name: ptw_permittowork_created_at_88a2fac3; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_created_at_88a2fac3 ON public.ptw_permittowork USING btree (created_at);

-- Name: ptw_permittowork_jenis_pekerjaan_d0da7019; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_jenis_pekerjaan_d0da7019 ON public.ptw_permittowork USING btree (jenis_pekerjaan);

-- Name: ptw_permittowork_jenis_pekerjaan_d0da7019_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_jenis_pekerjaan_d0da7019_like ON public.ptw_permittowork USING btree (jenis_pekerjaan varchar_pattern_ops);

-- Name: ptw_permittowork_nomor_bb08dbfb_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_nomor_bb08dbfb_like ON public.ptw_permittowork USING btree (nomor varchar_pattern_ops);

-- Name: ptw_permittowork_pemohon_id_1482993d; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_pemohon_id_1482993d ON public.ptw_permittowork USING btree (pemohon_id);

-- Name: ptw_permittowork_status_c5c08355; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_status_c5c08355 ON public.ptw_permittowork USING btree (status);

-- Name: ptw_permittowork_status_c5c08355_like; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_status_c5c08355_like ON public.ptw_permittowork USING btree (status varchar_pattern_ops);

-- Name: ptw_permittowork_updated_at_7b0891d0; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_permittowork_updated_at_7b0891d0 ON public.ptw_permittowork USING btree (updated_at);

-- Name: ptw_ptwapproval_approver_id_087cc6c8; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_ptwapproval_approver_id_087cc6c8 ON public.ptw_ptwapproval USING btree (approver_id);

-- Name: ptw_ptwapproval_created_at_1a679791; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_ptwapproval_created_at_1a679791 ON public.ptw_ptwapproval USING btree (created_at);

-- Name: ptw_ptwapproval_ptw_id_2d7a2ab3; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_ptwapproval_ptw_id_2d7a2ab3 ON public.ptw_ptwapproval USING btree (ptw_id);

-- Name: ptw_ptwapproval_updated_at_258f23a0; Type: INDEX; Schema: public; Owner: -
CREATE INDEX ptw_ptwapproval_updated_at_258f23a0 ON public.ptw_ptwapproval USING btree (updated_at);
