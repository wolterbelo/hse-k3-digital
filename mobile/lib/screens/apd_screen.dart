import 'package:flutter/material.dart';

import '../services/api_service.dart';
import '../widgets/common.dart';

/// APD yang diserahkan kepada saya. Tekan "Saya terima" sebagai tanda terima digital.
class ApdScreen extends StatefulWidget {
  const ApdScreen({super.key});
  @override
  State<ApdScreen> createState() => _ApdScreenState();
}

class _ApdScreenState extends State<ApdScreen> {
  List<dynamic> _items = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final me = ApiService.instance.user?['id']?.toString() ?? '';
      final data = await ApiService.instance.get('/apd/', {'penerima': me, 'page_size': '200'});
      if (mounted) setState(() => _items = (data as Map<String, dynamic>)['results'] as List<dynamic>);
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.status == 0 ? 'Butuh sinyal untuk melihat data APD.' : e.message);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _terima(Map<String, dynamic> a) async {
    try {
      await ApiService.instance.post('/apd/${a['id']}/terima/', {});
      if (mounted) showMsg(context, 'Penerimaan APD dikonfirmasi');
      _load();
    } on ApiException catch (e) {
      if (mounted) showMsg(context, e.status == 0 ? 'Butuh sinyal untuk konfirmasi.' : e.message, error: true);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('APD saya')),
      body: RefreshIndicator(
        onRefresh: _load,
        child: _loading
            ? ListView(children: const [Padding(padding: EdgeInsets.all(32), child: Center(child: CircularProgressIndicator()))])
            : _error != null
                ? ListView(children: [Padding(padding: const EdgeInsets.all(32), child: Text(_error!, textAlign: TextAlign.center))])
                : _items.isEmpty
                    ? ListView(children: const [
                        Padding(padding: EdgeInsets.all(32), child: Text('Belum ada APD yang dicatat untuk Anda.', textAlign: TextAlign.center)),
                      ])
                    : ListView.builder(
                        itemCount: _items.length,
                        itemBuilder: (_, i) {
                          final a = _items[i] as Map<String, dynamic>;
                          final diterima = a['diterima_pada'] != null;
                          final jatuhTempo = a['status_ganti'] == 'JATUH_TEMPO';
                          return Card(
                            margin: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                            child: ListTile(
                              contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                              title: Text('${a['jumlah']} x ${a['nama_item']}', style: const TextStyle(fontWeight: FontWeight.w700)),
                              subtitle: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                                Text('${a['kategori_display'] ?? ''}${(a['ukuran'] ?? '').toString().isNotEmpty ? ', ukuran ${a['ukuran']}' : ''}'),
                                Text('Diserahkan ${a['tanggal_serah']}'),
                                if (a['ganti_berikut'] != null)
                                  Text('Ganti berikutnya ${a['ganti_berikut']}${jatuhTempo ? ' (sudah waktunya)' : ''}',
                                      style: TextStyle(color: jatuhTempo ? Colors.red.shade800 : null)),
                              ]),
                              trailing: diterima
                                  ? const Icon(Icons.check_circle, color: Colors.green)
                                  : FilledButton(onPressed: () => _terima(a), child: const Text('Saya terima')),
                            ),
                          );
                        },
                      ),
      ),
    );
  }
}
