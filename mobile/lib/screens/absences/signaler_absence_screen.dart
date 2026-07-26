import 'package:flutter/material.dart';
import '../../core/api_client.dart';
import '../../core/theme.dart';
import '../../models/models.dart';

class SignalerAbsenceScreen extends StatefulWidget {
  const SignalerAbsenceScreen({super.key});

  @override
  State<SignalerAbsenceScreen> createState() => _SignalerAbsenceScreenState();
}

class _SignalerAbsenceScreenState extends State<SignalerAbsenceScreen> {
  final _formKey = GlobalKey<FormState>();
  final _motifCtrl = TextEditingController();

  bool _loadingRefs = true;
  bool _saving = false;
  String? _error;
  String? _success;

  List<Eleve> _eleves = [];
  int? _eleveId;
  String _type = 'injustifiée';
  bool _estRetard = false;
  DateTime _date = DateTime.now();
  TimeOfDay _heureDebut = const TimeOfDay(hour: 8, minute: 0);
  TimeOfDay _heureFin = const TimeOfDay(hour: 17, minute: 0);

  @override
  void initState() {
    super.initState();
    _loadEleves();
  }

  @override
  void dispose() {
    _motifCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadEleves() async {
    setState(() => _loadingRefs = true);
    try {
      final res = await ApiClient.instance.list('/api/eleves/eleves/', params: {'page_size': 300});
      setState(() => _eleves = ((res['results'] as List?) ?? []).map((e) => Eleve.fromJson(e)).toList());
    } catch (_) {
      setState(() => _error = 'Impossible de charger la liste des élèves.');
    } finally {
      setState(() => _loadingRefs = false);
    }
  }

  String _formatTime(TimeOfDay t) => '${t.hour.toString().padLeft(2, '0')}:${t.minute.toString().padLeft(2, '0')}';

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() {
      _saving = true;
      _error = null;
      _success = null;
    });

    try {
      await ApiClient.instance.create('/api/pedagogie/absences-eleves/', {
        'eleve': _eleveId,
        'date_absence': _date.toIso8601String().split('T').first,
        'heure_debut': '${_formatTime(_heureDebut)}:00',
        'heure_fin': '${_formatTime(_heureFin)}:00',
        'type': _type,
        'est_retard': _estRetard,
        'motif': _motifCtrl.text,
      });
      setState(() {
        _success = 'Absence enregistrée avec succès.';
        _motifCtrl.clear();
      });
    } catch (_) {
      setState(() => _error = "Impossible d'enregistrer l'absence.");
    } finally {
      setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Signaler une absence')),
      body: _loadingRefs
          ? const Center(child: CircularProgressIndicator(color: AppColors.indigo))
          : SingleChildScrollView(
              padding: const EdgeInsets.all(18),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (_error != null) ..._banner(_error!, AppColors.clay, AppColors.claySoft),
                    if (_success != null) ..._banner(_success!, AppColors.sage, AppColors.sageSoft),

                    DropdownButtonFormField<int>(
                      value: _eleveId,
                      decoration: const InputDecoration(labelText: 'Élève'),
                      isExpanded: true,
                      items: _eleves
                          .map((e) => DropdownMenuItem(value: e.id, child: Text('${e.displayName} — ${e.matricule}')))
                          .toList(),
                      onChanged: (v) => setState(() => _eleveId = v),
                      validator: (v) => v == null ? 'Champ requis' : null,
                    ),
                    const SizedBox(height: 14),

                    InkWell(
                      onTap: () async {
                        final picked = await showDatePicker(
                          context: context,
                          initialDate: _date,
                          firstDate: DateTime(2020),
                          lastDate: DateTime(2035),
                        );
                        if (picked != null) setState(() => _date = picked);
                      },
                      child: InputDecorator(
                        decoration: const InputDecoration(labelText: 'Date'),
                        child: Text('${_date.day}/${_date.month}/${_date.year}'),
                      ),
                    ),
                    const SizedBox(height: 14),

                    Row(
                      children: [
                        Expanded(
                          child: InkWell(
                            onTap: () async {
                              final picked = await showTimePicker(context: context, initialTime: _heureDebut);
                              if (picked != null) setState(() => _heureDebut = picked);
                            },
                            child: InputDecorator(
                              decoration: const InputDecoration(labelText: 'Heure début'),
                              child: Text(_formatTime(_heureDebut)),
                            ),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: InkWell(
                            onTap: () async {
                              final picked = await showTimePicker(context: context, initialTime: _heureFin);
                              if (picked != null) setState(() => _heureFin = picked);
                            },
                            child: InputDecorator(
                              decoration: const InputDecoration(labelText: 'Heure fin'),
                              child: Text(_formatTime(_heureFin)),
                            ),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 14),

                    Row(
                      children: [
                        Expanded(
                          child: DropdownButtonFormField<String>(
                            value: _type,
                            decoration: const InputDecoration(labelText: 'Type'),
                            items: const [
                              DropdownMenuItem(value: 'justifiée', child: Text('Justifiée')),
                              DropdownMenuItem(value: 'injustifiée', child: Text('Injustifiée')),
                            ],
                            onChanged: (v) => setState(() => _type = v!),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: SwitchListTile(
                            contentPadding: EdgeInsets.zero,
                            title: const Text('Retard', style: TextStyle(fontSize: 13)),
                            value: _estRetard,
                            onChanged: (v) => setState(() => _estRetard = v),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 14),

                    TextFormField(
                      controller: _motifCtrl,
                      decoration: const InputDecoration(labelText: 'Motif (optionnel)'),
                      maxLines: 2,
                    ),
                    const SizedBox(height: 22),

                    ElevatedButton(
                      onPressed: _saving ? null : _submit,
                      style: ElevatedButton.styleFrom(backgroundColor: AppColors.clay),
                      child: _saving
                          ? const SizedBox(height: 18, width: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                          : const Text("Enregistrer l'absence"),
                    ),
                  ],
                ),
              ),
            ),
    );
  }

  List<Widget> _banner(String text, Color color, Color bg) => [
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(10),
          margin: const EdgeInsets.only(bottom: 14),
          decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(8)),
          child: Text(text, style: TextStyle(color: color, fontSize: 12.5)),
        ),
      ];
}
