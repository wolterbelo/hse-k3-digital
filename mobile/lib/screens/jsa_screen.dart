import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:uuid/uuid.dart';

import '../config.dart';
import '../services/api_service.dart';
import '../services/local_db.dart';
import '../services/sync_service.dart';
import '../widgets/bukti_sheet.dart';
import '../widgets/common.dart';

/// JSA (Job Safety Analysis) di HP.
/// - Semua pengguna boleh membuat JSA, juga tanpa sinyal (masuk antrian, terkirim otomatis).
/// - JSA baru berstatus Draft; HSE Officer mendapat notifikasi untuk memeriksa & menyetujui.
/// - Pembuat boleh mengubah / menghapus JSA miliknya selama Draft (butuh sinyal).
/// - HSE Officer / Admin bisa menyetujui langsung dari HP (butuh sinyal).
class JsaScreen extends StatefulWidget {
  const JsaScreen({super.key});
  @override
  State<JsaScreen> createState() => _JsaScreenState();
}

class _JsaScreenState extends State<JsaScreen> {
  List<Map<String, dynamic>> _items = [];
  String _filter = 'SAYA'; // SAYA | DRAFT | DISETUJUI | SEMUA

  @override
  void initState() {
    super.initState();
    SyncService.instance.addListener(_load);
    _load();
  }

  @override
  void dispose() {
    SyncService.instance.removeListener(_load);
    super.dispose();
  }

  Future<void> _load() async {
    final db = LocalDb.instance;
    final server = await db.cache('jsa');
    final ids = server.map((e) => e['id']).toSet();
    final lokal = (await db.outbox(koleksi: 'jsa')).where((r) => !ids.contains(r['id'])).map((r) {
      return {
        ...jsonDecode(r['payload'] as String) as Map<String, dynamic>,
        'nomor': 'Belum bernomor',
        'status': r['status'] == 'ERROR' ? 'ERROR' : 'PENDING',
        'dibuat_oleh': ApiService.instance.user?['id'],
        'dibuat_oleh_nama': ApiService.instance.user?['nama'] ?? '',
        '_lokal': true,
        '_error': r['error'],
      };
    }).toList();
    if (mounted) setState(() => _items = [...lokal, ...server]);
  }

  List<Map<String, dynamic>> get _tampil {
    final saya = ApiService.instance.user?['id']?.toString();
    return _items.where((j) {
      switch (_filter) {
        case 'SAYA':
          return j['dibuat_oleh']?.toString() == saya;
        case 'DRAFT':
          return j['status'] == 'DRAFT';
        case 'DISETUJUI':
          return j['status'] == 'DISETUJUI';
        default:
          return true;
      }
    }).toList();
  }

  Future<void> _buka(Map<String, dynamic> j) async {
    await Navigator.push(context, MaterialPageRoute(builder: (_) => JsaDetailScreen(jsa: j)));
    _load();
  }

  @override
  Widget build(BuildContext context) {
    final list = _tampil;
    return Scaffold(
      appBar: AppBar(title: const Text('JSA')),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () async {
          await Navigator.push(context, MaterialPageRoute(builder: (_) => const JsaFormScreen()));
          _load();
        },
        icon: const Icon(Icons.add),
        label: const Text('Buat JSA'),
      ),
      body: Column(children: [
        const SyncBar(),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.fromLTRB(12, 10, 12, 0),
          child: Row(children: [
            for (final f in const [
              ['SAYA', 'Buatan saya'],
              ['DRAFT', 'Menunggu persetujuan'],
              ['DISETUJUI', 'Disetujui'],
              ['SEMUA', 'Semua'],
            ])
              Padding(
                padding: const EdgeInsets.only(right: 6),
                child: ChoiceChip(
                  label: Text(f[1]),
                  selected: _filter == f[0],
                  onSelected: (_) => setState(() => _filter = f[0]),
                ),
              ),
          ]),
        ),
        Expanded(
          child: RefreshIndicator(
            onRefresh: SyncService.instance.syncNow,
            child: list.isEmpty
                ? ListView(children: const [
                    Padding(
                      padding: EdgeInsets.all(32),
                      child: Text(
                        'Belum ada JSA di sini.\nTekan "Buat JSA" untuk menguraikan langkah pekerjaan, bahayanya, dan cara mengendalikannya.',
                        textAlign: TextAlign.center,
                        style: TextStyle(color: Colors.black54),
                      ),
                    ),
                  ])
                : ListView.builder(
                    padding: const EdgeInsets.only(bottom: 90),
                    itemCount: list.length,
                    itemBuilder: (_, i) {
                      final j = list[i];
                      final langkah = (j['langkah'] as List?) ?? const [];
                      return Card(
                        margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                        child: InkWell(
                          onTap: () => _buka(j),
                          child: Padding(
                            padding: const EdgeInsets.all(14),
                            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Row(children: [
                                Expanded(
                                  child: Text(j['pekerjaan'] ?? '-',
                                      style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
                                ),
                                StatusChip(j['status'] as String? ?? ''),
                              ]),
                              const SizedBox(height: 4),
                              Text('${j['nomor']}  ${langkah.length} langkah'),
                              Text(
                                '${j['lokasi'] ?? ''}  ${fmtTanggalSaja(j['tanggal'])}  oleh ${j['dibuat_oleh_nama'] ?? ''}',
                                style: const TextStyle(color: Colors.black54),
                              ),
                            ]),
                          ),
                        ),
                      );
                    },
                  ),
          ),
        ),
      ]),
    );
  }
}

String fmtTanggalSaja(dynamic iso) {
  final d = DateTime.tryParse(iso?.toString() ?? '');
  if (d == null) return '-';
  return '${d.day.toString().padLeft(2, '0')}-${d.month.toString().padLeft(2, '0')}-${d.year}';
}

// ---------------------------------------------------------------- detail

class JsaDetailScreen extends StatefulWidget {
  final Map<String, dynamic> jsa;
  const JsaDetailScreen({super.key, required this.jsa});
  @override
  State<JsaDetailScreen> createState() => _JsaDetailScreenState();
}

class _JsaDetailScreenState extends State<JsaDetailScreen> {
  late Map<String, dynamic> j = widget.jsa;
  bool _sibuk = false;

  bool get _lokal => j['_lokal'] == true;
  bool get _bisaUbah => !_lokal && j['bisa_ubah'] == true;
  bool get _bisaSetujui =>
      !_lokal && j['status'] == 'DRAFT' && ['HSE_OFFICER', 'ADMIN'].contains(ApiService.instance.role);

  Future<void> _aksi(Future<void> Function() kerja, String sukses) async {
    setState(() => _sibuk = true);
    try {
      await kerja();
      await SyncService.instance.syncNow();
      if (mounted) {
        showMsg(context, sukses);
        Navigator.pop(context);
      }
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.message, error: true);
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  Future<void> _hapus() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Hapus JSA?'),
        content: Text('${j['nomor']} - ${j['pekerjaan']} akan dihapus.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Batal')),
          TextButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Hapus')),
        ],
      ),
    );
    if (ok != true) return;
    await _aksi(() async {
      await ApiService.instance.delete('/jsa/${j['id']}/');
      await LocalDb.instance.deleteCache('jsa', j['id'].toString());
    }, 'JSA dihapus');
  }

  @override
  Widget build(BuildContext context) {
    final langkah = ((j['langkah'] as List?) ?? const []).cast<Map>();
    final apd = ((j['apd'] as List?) ?? const []).map((e) => e.toString()).toList();
    return Scaffold(
      appBar: AppBar(
        title: Text(j['nomor']?.toString() ?? 'JSA'),
        actions: [
          if (_bisaUbah)
            IconButton(
              tooltip: 'Ubah',
              icon: const Icon(Icons.edit_outlined),
              onPressed: _sibuk
                  ? null
                  : () async {
                      final berubah = await Navigator.push<bool>(
                          context, MaterialPageRoute(builder: (_) => JsaFormScreen(jsa: j)));
                      if (berubah == true && context.mounted) Navigator.pop(context);
                    },
            ),
          if (_bisaUbah)
            IconButton(tooltip: 'Hapus', icon: const Icon(Icons.delete_outline), onPressed: _sibuk ? null : _hapus),
        ],
      ),
      body: ListView(padding: const EdgeInsets.all(16), children: [
        Row(children: [
          Expanded(
            child: Text(j['pekerjaan'] ?? '-', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700)),
          ),
          StatusChip(j['status'] as String? ?? ''),
        ]),
        const SizedBox(height: 6),
        _baris('Lokasi', j['lokasi']),
        _baris('Departemen', j['departemen']),
        _baris('Tanggal', fmtTanggalSaja(j['tanggal'])),
        _baris('PTW terkait', j['ptw_nomor']),
        _baris('Dibuat oleh', j['dibuat_oleh_nama']),
        if (j['status'] == 'DISETUJUI')
          _baris('Disetujui', '${j['disetujui_oleh_nama'] ?? ''}  ${fmtTanggal(j['disetujui_pada'])}'),
        if (_lokal)
          Padding(
            padding: const EdgeInsets.only(top: 8),
            child: Text(
              j['status'] == 'ERROR'
                  ? 'Gagal terkirim: ${j['_error'] ?? ''}'
                  : 'Tersimpan di HP, akan terkirim otomatis saat ada sinyal.',
              style: TextStyle(color: Color(j['status'] == 'ERROR' ? Warna.merah : Warna.oranye)),
            ),
          ),
        const Divider(height: 28),
        const Text('APD wajib', style: TextStyle(fontWeight: FontWeight.w600)),
        const SizedBox(height: 6),
        apd.isEmpty
            ? const Text('-')
            : Wrap(spacing: 6, runSpacing: 6, children: [for (final a in apd) Chip(label: Text(a))]),
        if ((j['peralatan'] ?? '').toString().trim().isNotEmpty) ...[
          const SizedBox(height: 12),
          const Text('Peralatan', style: TextStyle(fontWeight: FontWeight.w600)),
          Text(j['peralatan'].toString()),
        ],
        const SizedBox(height: 16),
        Text('Langkah pekerjaan (${langkah.length})', style: const TextStyle(fontWeight: FontWeight.w600)),
        for (var i = 0; i < langkah.length; i++)
          Card(
            margin: const EdgeInsets.only(top: 8),
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('${i + 1}. ${langkah[i]['langkah'] ?? ''}', style: const TextStyle(fontWeight: FontWeight.w700)),
                const SizedBox(height: 6),
                _label('Potensi bahaya', langkah[i]['bahaya'], Warna.merah),
                _label('Pengendalian', langkah[i]['pengendalian'], Warna.hijau),
                _label('Pelaksana', langkah[i]['pic'], Warna.biru),
              ]),
            ),
          ),
        const SizedBox(height: 20),
        if (_bisaSetujui)
          FilledButton.icon(
            style: FilledButton.styleFrom(backgroundColor: const Color(Warna.hijau), minimumSize: const Size(0, 48)),
            onPressed: _sibuk
                ? null
                : () async {
                    // menyetujui WAJIB foto / scan lembar JSA yang sudah ditandatangani
                    final bukti = await mintaBukti(
                      context,
                      judul: 'Setujui ${j['nomor'] ?? 'JSA'}',
                      penjelasan: 'Cetak JSA dari web, tandatangani bagian persetujuan, lalu foto / scan lembarnya.',
                      tombol: 'Unggah & setujui',
                    );
                    if (bukti == null) return;
                    await _aksi(() async {
                      await ApiService.instance.postBukti('/jsa/${j['id']}/setujui/', bukti.path);
                    }, 'JSA disetujui, scan tersimpan');
                  },
            icon: const Icon(Icons.verified_outlined),
            label: const Text('Setujui JSA (unggah scan)'),
          ),
        if (j['status'] == 'DRAFT' && !_bisaSetujui)
          const Text('Menunggu diperiksa dan disetujui HSE Officer.', style: TextStyle(color: Colors.black54)),
      ]),
    );
  }

  Widget _baris(String label, dynamic nilai) {
    final teks = (nilai ?? '').toString().trim();
    if (teks.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(top: 2),
      child: Text.rich(TextSpan(children: [
        TextSpan(text: '$label: ', style: const TextStyle(color: Colors.black54)),
        TextSpan(text: teks),
      ])),
    );
  }

  Widget _label(String label, dynamic nilai, int warna) {
    final teks = (nilai ?? '').toString().trim();
    if (teks.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(top: 4),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(label, style: TextStyle(fontSize: 12, color: Color(warna), fontWeight: FontWeight.w600)),
        Text(teks),
      ]),
    );
  }
}

// ---------------------------------------------------------------- form

class _Langkah {
  final langkah = TextEditingController();
  final bahaya = TextEditingController();
  final pengendalian = TextEditingController();
  final pic = TextEditingController();

  _Langkah([Map? awal]) {
    langkah.text = (awal?['langkah'] ?? '').toString();
    bahaya.text = (awal?['bahaya'] ?? '').toString();
    pengendalian.text = (awal?['pengendalian'] ?? '').toString();
    pic.text = (awal?['pic'] ?? '').toString();
  }

  Map<String, String> get data => {
        'langkah': langkah.text.trim(),
        'bahaya': bahaya.text.trim(),
        'pengendalian': pengendalian.text.trim(),
        'pic': pic.text.trim(),
      };

  void dispose() {
    langkah.dispose();
    bahaya.dispose();
    pengendalian.dispose();
    pic.dispose();
  }
}

/// Form buat JSA baru (bisa tanpa sinyal) atau ubah JSA Draft (butuh sinyal).
class JsaFormScreen extends StatefulWidget {
  final Map<String, dynamic>? jsa;
  const JsaFormScreen({super.key, this.jsa});
  @override
  State<JsaFormScreen> createState() => _JsaFormScreenState();
}

class _JsaFormScreenState extends State<JsaFormScreen> {
  final _form = GlobalKey<FormState>();
  final _pekerjaan = TextEditingController();
  final _lokasi = TextEditingController();
  final _departemen = TextEditingController();
  final _peralatan = TextEditingController();
  final _apdLain = TextEditingController();
  DateTime _tanggal = DateTime.now();
  String? _ptw;
  List<Map<String, dynamic>> _daftarPtw = [];
  final List<_Langkah> _langkah = [];
  bool _sibuk = false;

  // APD umum - centang yang berlaku. Silakan tambah sesuai perusahaan.
  static const _opsiApd = [
    'Helm', 'Sepatu safety', 'Kacamata', 'Sarung tangan', 'Rompi reflektif', 'Body harness',
    'Kedok las', 'Masker respirator', 'Earplug', 'Face shield', 'Apron',
  ];
  final Set<String> _apd = {'Helm', 'Sepatu safety'};

  bool get _ubah => widget.jsa != null;

  @override
  void initState() {
    super.initState();
    final j = widget.jsa;
    if (j != null) {
      _pekerjaan.text = (j['pekerjaan'] ?? '').toString();
      _lokasi.text = (j['lokasi'] ?? '').toString();
      _departemen.text = (j['departemen'] ?? '').toString();
      _peralatan.text = (j['peralatan'] ?? '').toString();
      _tanggal = DateTime.tryParse((j['tanggal'] ?? '').toString()) ?? DateTime.now();
      _ptw = j['ptw']?.toString();
      _apd
        ..clear()
        ..addAll(((j['apd'] as List?) ?? const []).map((e) => e.toString()));
      for (final l in ((j['langkah'] as List?) ?? const []).cast<Map>()) {
        _langkah.add(_Langkah(l));
      }
    } else {
      _departemen.text = (ApiService.instance.user?['departemen'] ?? '').toString();
    }
    if (_langkah.isEmpty) _langkah.add(_Langkah());
    _muatPtw();
  }

  Future<void> _muatPtw() async {
    final list = await LocalDb.instance.cache('ptw');
    if (!mounted) return;
    setState(() {
      _daftarPtw = list;
      if (_ptw != null && !_daftarPtw.any((p) => p['id'].toString() == _ptw)) _ptw = null;
    });
  }

  @override
  void dispose() {
    for (final c in [_pekerjaan, _lokasi, _departemen, _peralatan, _apdLain]) {
      c.dispose();
    }
    for (final l in _langkah) {
      l.dispose();
    }
    super.dispose();
  }

  Future<void> _pilihTanggal() async {
    final d = await showDatePicker(
      context: context,
      initialDate: _tanggal,
      firstDate: DateTime.now().subtract(const Duration(days: 365)),
      lastDate: DateTime.now().add(const Duration(days: 365)),
    );
    if (d != null) setState(() => _tanggal = d);
  }

  void _tambahApd() {
    final a = _apdLain.text.trim();
    if (a.isEmpty) return;
    setState(() {
      _apd.add(a);
      _apdLain.clear();
    });
  }

  String get _tanggalIso =>
      '${_tanggal.year}-${_tanggal.month.toString().padLeft(2, '0')}-${_tanggal.day.toString().padLeft(2, '0')}';

  Future<void> _simpan() async {
    if (!_form.currentState!.validate()) return;
    final langkah = _langkah.map((l) => l.data).where((l) => l.values.any((v) => v.isNotEmpty)).toList();
    if (langkah.isEmpty) {
      showMsg(context, 'Isi minimal satu langkah pekerjaan', error: true);
      return;
    }
    final data = <String, dynamic>{
      'pekerjaan': _pekerjaan.text.trim(),
      'lokasi': _lokasi.text.trim(),
      'departemen': _departemen.text.trim(),
      'tanggal': _tanggalIso,
      'ptw': _ptw,
      'apd': _apd.toList(),
      'peralatan': _peralatan.text.trim(),
      'langkah': langkah,
    };
    if (_ubah) {
      setState(() => _sibuk = true);
      try {
        await ApiService.instance.patch('/jsa/${widget.jsa!['id']}/', data);
        await SyncService.instance.syncNow();
        if (!mounted) return;
        showMsg(context, 'Perubahan JSA disimpan');
        Navigator.pop(context, true);
      } on ApiException catch (e) {
        if (mounted) showMsg(context, e.message, error: true);
      } finally {
        if (mounted) setState(() => _sibuk = false);
      }
      return;
    }
    await SyncService.instance.enqueue('jsa', {'id': const Uuid().v4(), ...data});
    if (!mounted) return;
    showMsg(context, 'JSA tersimpan dan dikirim ke HSE Officer untuk disetujui.');
    Navigator.pop(context, true);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(_ubah ? 'Ubah JSA' : 'Buat JSA')),
      body: Form(
        key: _form,
        child: ListView(padding: const EdgeInsets.all(16), children: [
          TextFormField(
            controller: _pekerjaan,
            decoration: const InputDecoration(labelText: 'Nama pekerjaan', hintText: 'mis. Ganti belt conveyor line 2'),
            validator: (v) => (v ?? '').trim().isEmpty ? 'Wajib diisi' : null,
          ),
          const SizedBox(height: 12),
          TextFormField(controller: _lokasi, decoration: const InputDecoration(labelText: 'Lokasi')),
          const SizedBox(height: 12),
          Row(children: [
            Expanded(child: TextFormField(controller: _departemen, decoration: const InputDecoration(labelText: 'Departemen'))),
            const SizedBox(width: 10),
            Expanded(
              child: OutlinedButton(
                style: OutlinedButton.styleFrom(minimumSize: const Size(0, 56)),
                onPressed: _pilihTanggal,
                child: Text('Tanggal\n${fmtTanggalSaja(_tanggalIso)}', textAlign: TextAlign.center),
              ),
            ),
          ]),
          const SizedBox(height: 12),
          DropdownButtonFormField<String?>(
            initialValue: _ptw,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'PTW terkait (opsional)'),
            items: [
              const DropdownMenuItem<String?>(value: null, child: Text('Tidak ada')),
              for (final p in _daftarPtw)
                DropdownMenuItem<String?>(
                  value: p['id'].toString(),
                  child: Text('${p['nomor']} - ${p['judul'] ?? ''}', overflow: TextOverflow.ellipsis),
                ),
            ],
            onChanged: (v) => setState(() => _ptw = v),
          ),
          const SizedBox(height: 16),
          const Text('APD wajib', style: TextStyle(fontWeight: FontWeight.w600)),
          Wrap(spacing: 6, children: [
            for (final a in {..._opsiApd, ..._apd})
              FilterChip(
                label: Text(a),
                selected: _apd.contains(a),
                onSelected: (s) => setState(() => s ? _apd.add(a) : _apd.remove(a)),
              ),
          ]),
          Row(children: [
            Expanded(
              child: TextField(
                controller: _apdLain,
                decoration: const InputDecoration(labelText: 'APD lain'),
                onSubmitted: (_) => _tambahApd(),
              ),
            ),
            TextButton(onPressed: _tambahApd, child: const Text('Tambah')),
          ]),
          const SizedBox(height: 12),
          TextFormField(
            controller: _peralatan,
            maxLines: 2,
            decoration: const InputDecoration(labelText: 'Peralatan yang digunakan'),
          ),
          const SizedBox(height: 20),
          Text('Langkah pekerjaan (${_langkah.length})', style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16)),
          const Text('Uraikan urutan kerja, bahaya di tiap langkah, dan cara mengendalikannya.',
              style: TextStyle(color: Colors.black54)),
          for (var i = 0; i < _langkah.length; i++) _kartuLangkah(i),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: () => setState(() => _langkah.add(_Langkah())),
            icon: const Icon(Icons.add),
            label: const Text('Tambah langkah'),
          ),
          const SizedBox(height: 24),
          FilledButton(
            style: FilledButton.styleFrom(minimumSize: const Size(0, 50)),
            onPressed: _sibuk ? null : _simpan,
            child: Text(_ubah ? 'Simpan perubahan' : 'Simpan & kirim ke HSE'),
          ),
          if (!_ubah)
            const Padding(
              padding: EdgeInsets.only(top: 8),
              child: Text('Tanpa sinyal pun aman: JSA tersimpan di HP dan terkirim otomatis.',
                  textAlign: TextAlign.center, style: TextStyle(color: Colors.black54)),
            ),
        ]),
      ),
    );
  }

  Widget _kartuLangkah(int i) {
    final l = _langkah[i];
    return Card(
      key: ObjectKey(l),
      margin: const EdgeInsets.only(top: 10),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(12, 6, 12, 12),
        child: Column(children: [
          Row(children: [
            Text('Langkah ${i + 1}', style: const TextStyle(fontWeight: FontWeight.w700)),
            const Spacer(),
            if (_langkah.length > 1)
              IconButton(
                tooltip: 'Hapus langkah',
                icon: const Icon(Icons.close),
                onPressed: () {
                  final hapus = _langkah[i];
                  setState(() => _langkah.removeAt(i));
                  WidgetsBinding.instance.addPostFrameCallback((_) => hapus.dispose());
                },
              ),
          ]),
          TextFormField(
            controller: l.langkah,
            maxLines: 2,
            minLines: 1,
            decoration: const InputDecoration(labelText: 'Uraian langkah'),
            validator: (v) {
              final kosong = (v ?? '').trim().isEmpty;
              final adaIsi = [l.bahaya, l.pengendalian, l.pic].any((c) => c.text.trim().isNotEmpty);
              return kosong && (adaIsi || i == 0) ? 'Uraian langkah wajib diisi' : null;
            },
          ),
          const SizedBox(height: 8),
          TextFormField(
            controller: l.bahaya,
            maxLines: 3,
            minLines: 1,
            decoration: const InputDecoration(labelText: 'Potensi bahaya'),
          ),
          const SizedBox(height: 8),
          TextFormField(
            controller: l.pengendalian,
            maxLines: 3,
            minLines: 1,
            decoration: const InputDecoration(labelText: 'Pengendalian'),
          ),
          const SizedBox(height: 8),
          TextFormField(controller: l.pic, decoration: const InputDecoration(labelText: 'Pelaksana')),
        ]),
      ),
    );
  }
}
