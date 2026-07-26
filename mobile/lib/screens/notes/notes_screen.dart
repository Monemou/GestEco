import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';

class NotesScreen extends StatefulWidget {
  final int? eleveId;
  const NotesScreen({super.key, this.eleveId});

  @override
  State<NotesScreen> createState() => _NotesScreenState();
}

class _NotesScreenState extends State<NotesScreen> {
  late Future<List<Note>> _future;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<List<Note>> _load() async {
    final res = await ApiClient.instance.list('/api/pedagogie/notes/', params: {
      if (widget.eleveId != null) 'eleve': widget.eleveId,
      'ordering': '-date_eval',
      'page_size': 100,
    });
    final results = (res['results'] as List?) ?? [];
    return results.map((e) => Note.fromJson(e as Map<String, dynamic>)).toList();
  }

  Color _noteColor(double valeur) {
    if (valeur >= 14) return AppColors.sage;
    if (valeur >= 10) return AppColors.amber;
    return AppColors.clay;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Notes')),
      body: FutureBuilder<List<Note>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) return const LoadingState();
          if (snapshot.hasError) {
            return ErrorState(message: 'Impossible de charger les notes.', onRetry: () => setState(() => _future = _load()));
          }
          final notes = snapshot.data ?? [];
          if (notes.isEmpty) return const EmptyState(message: 'Aucune note enregistrée pour le moment.');

          return RefreshIndicator(
            onRefresh: () async => setState(() => _future = _load()),
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: notes.length,
              itemBuilder: (context, i) {
                final n = notes[i];
                return RegistryCard(
                  child: Row(
                    children: [
                      Container(
                        width: 46,
                        height: 46,
                        alignment: Alignment.center,
                        decoration: BoxDecoration(
                          color: _noteColor(n.valeur).withOpacity(0.12),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          n.valeur.toStringAsFixed(1),
                          style: AppTheme.mono(size: 14, weight: FontWeight.w700, color: _noteColor(n.valeur)),
                        ),
                      ),
                      const SizedBox(width: 14),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(n.matiereLibelle, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                            const SizedBox(height: 2),
                            Text('${n.typeEval} · ${n.dateEval}', style: const TextStyle(color: AppColors.slate, fontSize: 12)),
                            if (n.commentaire != null && n.commentaire!.isNotEmpty) ...[
                              const SizedBox(height: 4),
                              Text(n.commentaire!, style: const TextStyle(fontSize: 12.5, fontStyle: FontStyle.italic)),
                            ],
                          ],
                        ),
                      ),
                    ],
                  ),
                );
              },
            ),
          );
        },
      ),
    );
  }
}
