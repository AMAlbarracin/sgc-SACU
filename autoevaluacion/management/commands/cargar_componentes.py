# autoevaluacion/management/commands/cargar_componentes.py
from django.core.management.base import BaseCommand
from autoevaluacion.models import Dimension, Componente

class Command(BaseCommand):
    help = 'Carga los componentes de la Guía ARCU-SUR 2016'

    def handle(self, *args, **options):
        if Componente.objects.exists():
            self.stdout.write(self.style.WARNING('Los componentes ya están cargados.'))
            return

        componentes_data = [
            # Dimensión 1
            (1, "1.1", "Características de la Carrera y su inserción institucional"),
            (1, "1.2", "Organización, gobierno, gestión y administración de la carrera"),
            (1, "1.3", "Sistema de evaluación del proceso de gestión"),
            (1, "1.4", "Procesos de admisión y de incorporación"),
            (1, "1.5", "Políticas y programas de bienestar institucional"),
            (1, "1.6", "Proceso de autoevaluación"),
            # Dimensión 2
            (2, "2.1", "Objetivo, Perfil y Plan de Estudios"),
            (2, "2.2", "Procesos de enseñanza y aprendizaje"),
            (2, "2.3", "Investigación, Desarrollo Tecnológico e Innovación"),
            (2, "2.4", "Extensión, vinculación y cooperación"),
            # Dimensión 3
            (3, "3.1", "Estudiantes"),
            (3, "3.2", "Graduados"),
            (3, "3.3", "Docentes"),
            (3, "3.4", "Personal de apoyo"),
            # Dimensión 4
            (4, "4.1", "Infraestructura física y logística"),
            (4, "4.2", "Biblioteca"),
            (4, "4.3", "Instalaciones especiales y laboratorios"),
        ]

        for dim_num, codigo, nombre in componentes_data:
            dim, _ = Dimension.objects.get_or_create(numero=dim_num)
            Componente.objects.create(codigo=codigo, nombre=nombre, dimension=dim)

        self.stdout.write(self.style.SUCCESS('Componentes cargados exitosamente.'))