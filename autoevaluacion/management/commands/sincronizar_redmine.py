# autoevaluacion/management/commands/sincronizar_redmine.py
from django.core.management.base import BaseCommand
from autoevaluacion.models import RegistroAutoevaluacion
from autoevaluacion.services.redmine_service import crear_issue_redmine

class Command(BaseCommand):
    help = 'Sincroniza registros locales sin Issue en Redmine'

    def handle(self, *args, **options):
        # Buscar registros sin redmine_issue_id
        registros_sin_redmine = RegistroAutoevaluacion.objects.filter(redmine_issue_id__isnull=True)
        
        if not registros_sin_redmine:
            self.stdout.write(self.style.SUCCESS('✅ Todos los registros ya están sincronizados con Redmine.'))
            return

        self.stdout.write(f'🔄 Encontrados {registros_sin_redmine.count()} registros sin Issue en Redmine.')
        
        for registro in registros_sin_redmine:
            self.stdout.write(f'  - Procesando registro ID {registro.id} ({registro.componente.codigo})...')
            issue_id = crear_issue_redmine(
                registro.componente.codigo,
                registro.tipo,
                registro.descripcion
            )
            if issue_id:
                registro.redmine_issue_id = issue_id
                registro.save()
                self.stdout.write(self.style.SUCCESS(f'    ✅ Issue creado con ID {issue_id}'))
            else:
                self.stdout.write(self.style.ERROR('    ❌ Error al crear Issue en Redmine'))

        self.stdout.write(self.style.SUCCESS('✅ Sincronización completada.'))