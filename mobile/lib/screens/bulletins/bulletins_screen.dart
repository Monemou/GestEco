import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';
import '../../widgets/state_widgets.dart';
import '../../widgets/stamp_badge.dart';

class BulletinsScreen extends StatefulWidget {
  final int? eleveId;
  const BulletinsScreen({super.key, this.eleveId});

  @override
  State<BulletinsScreen> createState() => _BulletinsScreenState();
}

class _BulletinsScreenState extends State<BulletinsScreen> {
  late Future<List<Bulletin>> _future;

  @override
  void initState() {
    super.initState();
    _future = _load();
  }

  Future<List<Bulletin>> _load() async {
    final res = await ApiClient.instance.list('/api/pedagogie/bulletins/', params: {
      if (widget.eleveId != null) 'eleve': widget.eleveId,
      'page_size': 50,
    });
    final results = (res['results'] as List?) ?? [];
    return results.map((e) => Bulletin.fromJson(e as Map<String, dynamic>)).toList();
  }

  StampTone _decisionTone(String decision) {
    if (decision.startsWith('admis')) return StampTone.positif;
    if (decision == 'redoublant' || decision == 'ajourné') return StampTone.attente;
    return StampTone.negatif;
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Bulletins')),
      body: FutureBuilder<List<Bulletin>>(
        future: _future,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) return const LoadingState();
          if (snapshot.hasError) {
            return ErrorState(message: 'Impossible de charger les bulletins.', onRetry: () => setState(() => _future = _load()));
          }
          final bulletins = snapshot.data ?? [];
          if (bulletins.isEmpty) {
            return const EmptyState(message: "Aucun bulletin publié pour l'instant. Il apparaîtra ici dès sa publication.");
          }

          return RefreshIndicator(
            onRefresh: () async => setState(() => _future = _load()),
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: bulletins.length,
              itemBuilder: (context, i) {
                final b = bulletins[i];
                return RegistryCard(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Moyenne : ${b.moyenneGenerale}/20',
                            style: AppTheme.mono(size: 15, weight: FontWeight.w700, color: AppColors.indigo),
                          ),
                          StampBadge(label: b.decision, tone: _decisionTone(b.decision)),
                        ],
                      ),
                      if (b.rang != null) ...[
                        const SizedBox(height: 4),
                        Text('Rang : ${b.rang}', style: const TextStyle(fontSize: 12.5, color: AppColors.slate)),
                      ],
                      if (b.appreciation != null && b.appreciation!.isNotEmpty) ...[
                        const SizedBox(height: 8),
                        Text(b.appreciation!, style: const TextStyle(fontSize: 13)),
                      ],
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
