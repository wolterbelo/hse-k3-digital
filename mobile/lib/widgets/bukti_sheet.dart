import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';

import '../config.dart';

/// Hasil lembar bukti: path foto/scan + catatan.
class BuktiDipilih {
  final String path;
  final String catatan;
  const BuktiDipilih(this.path, this.catatan);
}

/// Lembar "unggah bukti dulu, baru status berubah".
/// Tombol kirim baru aktif setelah foto / scan dipilih. Mengembalikan null bila dibatalkan.
///
/// Dipakai: tutup PTW, lapor selesai CAPA, setujui JSA.
Future<BuktiDipilih?> mintaBukti(
  BuildContext context, {
  required String judul,
  required String penjelasan,
  String tombol = 'Unggah & simpan',
  String? labelCatatan,
  bool catatanWajib = false,
}) {
  return showModalBottomSheet<BuktiDipilih>(
    context: context,
    isScrollControlled: true,
    useSafeArea: true,
    builder: (_) => _LembarBukti(
      judul: judul,
      penjelasan: penjelasan,
      tombol: tombol,
      labelCatatan: labelCatatan,
      catatanWajib: catatanWajib,
    ),
  );
}

class _LembarBukti extends StatefulWidget {
  final String judul, penjelasan, tombol;
  final String? labelCatatan;
  final bool catatanWajib;
  const _LembarBukti({
    required this.judul,
    required this.penjelasan,
    required this.tombol,
    this.labelCatatan,
    this.catatanWajib = false,
  });

  @override
  State<_LembarBukti> createState() => _LembarBuktiState();
}

class _LembarBuktiState extends State<_LembarBukti> {
  String? _path;
  final _catatan = TextEditingController();
  String? _galat;

  @override
  void dispose() {
    _catatan.dispose();
    super.dispose();
  }

  Future<void> _ambil(ImageSource src) async {
    // kualitas cukup tinggi agar tulisan & tanda tangan pada scan tetap terbaca
    final x = await ImagePicker().pickImage(source: src, imageQuality: 85, maxWidth: 2200);
    if (x != null) setState(() { _path = x.path; _galat = null; });
  }

  void _kirim() {
    if (_path == null) {
      setState(() => _galat = 'Ambil foto / scan bukti terlebih dahulu.');
      return;
    }
    if (widget.catatanWajib && _catatan.text.trim().isEmpty) {
      setState(() => _galat = '${widget.labelCatatan ?? 'Catatan'} wajib diisi.');
      return;
    }
    Navigator.pop(context, BuktiDipilih(_path!, _catatan.text.trim()));
  }

  @override
  Widget build(BuildContext context) {
    final bawah = MediaQuery.of(context).viewInsets.bottom;
    return Padding(
      padding: EdgeInsets.fromLTRB(16, 16, 16, 16 + bawah),
      child: SingleChildScrollView(
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, mainAxisSize: MainAxisSize.min, children: [
          Text(widget.judul, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700)),
          const SizedBox(height: 8),
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(color: Colors.orange.shade50, borderRadius: BorderRadius.circular(8)),
            child: Text('Status baru berubah setelah bukti diunggah. Tanpa foto / scan, status tetap seperti sekarang.',
                style: TextStyle(color: Colors.orange.shade900, fontWeight: FontWeight.w600)),
          ),
          const SizedBox(height: 8),
          Text(widget.penjelasan, style: const TextStyle(color: Colors.black54)),
          const SizedBox(height: 12),
          if (_path != null)
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: Image.file(File(_path!), height: 180, fit: BoxFit.cover),
            ),
          const SizedBox(height: 8),
          Row(children: [
            Expanded(
              child: OutlinedButton.icon(
                onPressed: () => _ambil(ImageSource.camera),
                icon: const Icon(Icons.photo_camera_outlined),
                label: Text(_path == null ? 'Foto / scan' : 'Foto ulang'),
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: OutlinedButton.icon(
                onPressed: () => _ambil(ImageSource.gallery),
                icon: const Icon(Icons.photo_library_outlined),
                label: const Text('Dari galeri'),
              ),
            ),
          ]),
          if (widget.labelCatatan != null) ...[
            const SizedBox(height: 12),
            TextField(
              controller: _catatan,
              maxLines: 3,
              decoration: InputDecoration(
                labelText: '${widget.labelCatatan}${widget.catatanWajib ? ' *' : ''}',
                border: const OutlineInputBorder(),
              ),
            ),
          ],
          if (_galat != null)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(_galat!, style: TextStyle(color: Colors.red.shade800)),
            ),
          const SizedBox(height: 14),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: const Color(Warna.hijau), minimumSize: const Size(0, 48)),
            onPressed: _path == null ? null : _kirim,
            child: Text(widget.tombol),
          ),
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Batal')),
        ]),
      ),
    );
  }
}
