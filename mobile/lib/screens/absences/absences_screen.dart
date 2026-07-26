import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';
import '../../widgets/stamp_badge.dart';

class AbsencesScreen extends StatefulWidget {
  final int? eleveId;
  const AbsencesScreen({super.key, this.eleveId});

  @override
  State<AbsencesScreen> createState() => _AbsencesScreenState();
}

class _AbsencesScreenState extends State<AbsencesScreen> {
  late Future<List<AbsenceEleve>> _future;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<List<AbsenceEleve>> _load() async {
    final res = await ApiClient.instance.list('/api/pedagogie/absences-eleves/', params: {
      if (widget.eleveId != null) 'eleve': widget.eleveId,
      'ordering': '-date_absence',
      'page_size': 100,
    });
    final results = (res['results'] as List?) ?? [];
    return results.map((e) => AbsenceEleve.fromJson(e as Map<String, dynamic>)).toList();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Absences')),
      body: FutureBuilder<List<AbsenceEleve>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) return const LoadingState();
          if (snapshot.hasError) {
            return ErrorState(message: 'Impossible de charger les absences.', onRetry: () => setState(() => _future = _load()));
          }
          final absences = snapshot.data ?? [];
          if (absences.isEmpty) return const EmptyState(message: "Aucune absence enregistrée. C'est excellent !");

          return RefreshIndicator(
            onRefresh: () async => setState(() => _future = _load()),
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: absences.length,
              itemBuilder: (context, i) {
                final a = absences[i];
                return RegistryCard(
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(a.dateAbsence, style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14)),
                            if (a.motif != null && a.motif!.isNotEmpty) ...[
                              const SizedBox(height: 3),
                              Text(a.motif!, style: const TextStyle(fontSize: 12.5, color: Colors.black54)),
                            ],
                            if (a.estRetard) ...[
                              const SizedBox(height: 4),
                              const Text('Retard signalé', style: TextStyle(fontSize: 11.5, color: Colors.orange)),
                            ],
                          ],
                        ),
                      ),
                      StampBadge(
                        label: a.type,
                        tone: a.type == 'justifiée' ? StampTone.positif : StampTone.negatif,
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
