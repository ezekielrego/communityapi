from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from api.models import Location, Subject, SchoolClass, Staff
from django.utils import timezone
from datetime import date

User = get_user_model()

class Command(BaseCommand):
    help = 'Create test users for each role in the system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete existing test users before creating new ones',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Deleting existing test users...')
            User.objects.filter(username__startswith='test_').delete()
            self.stdout.write(self.style.SUCCESS('Existing test users deleted.'))

        # Create sample data first
        self.create_sample_data()
        
        # Create users for each role
        self.stdout.write('Creating admin user...')
        self.create_admin_user()
        self.stdout.write('Creating teacher users...')
        self.create_teacher_users()
        self.stdout.write('Creating student users...')
        self.create_student_users()
        self.stdout.write('Creating staff users...')
        self.create_staff_users()
        self.stdout.write('Creating parent users...')
        self.create_parent_users()
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created test users for all roles!')
        )

    def create_sample_data(self):
        """Create sample locations, subjects, and classes"""
        # Create locations
        locations = [
            {'name': 'Main Campus', 'code': 'MAIN'},
            {'name': 'Secondary Campus', 'code': 'SEC'},
            {'name': 'Primary Campus', 'code': 'PRI'},
        ]
        
        for loc_data in locations:
            location, created = Location.objects.get_or_create(
                code=loc_data['code'],
                defaults=loc_data
            )
            if created:
                self.stdout.write(f'Created location: {location}')

        # Create subjects
        subjects = [
            {'name': 'Mathematics', 'code': 'MATH', 'description': 'Core mathematics curriculum'},
            {'name': 'English Language', 'code': 'ENG', 'description': 'English language and literature'},
            {'name': 'Science', 'code': 'SCI', 'description': 'General science'},
            {'name': 'History', 'code': 'HIST', 'description': 'World and local history'},
            {'name': 'Geography', 'code': 'GEO', 'description': 'Physical and human geography'},
        ]
        
        for subj_data in subjects:
            subject, created = Subject.objects.get_or_create(
                code=subj_data['code'],
                defaults=subj_data
            )
            if created:
                self.stdout.write(f'Created subject: {subject}')

        # Create school classes
        current_year = timezone.now().year
        classes = [
            {'name': 'Grade 1', 'year': current_year, 'section': 'A'},
            {'name': 'Grade 1', 'year': current_year, 'section': 'B'},
            {'name': 'Grade 2', 'year': current_year, 'section': 'A'},
            {'name': 'Grade 3', 'year': current_year, 'section': 'A'},
            {'name': 'Grade 4', 'year': current_year, 'section': 'A'},
            {'name': 'Grade 5', 'year': current_year, 'section': 'A'},
        ]
        
        for class_data in classes:
            school_class, created = SchoolClass.objects.get_or_create(
                name=class_data['name'],
                year=class_data['year'],
                section=class_data['section'],
                defaults=class_data
            )
            if created:
                self.stdout.write(f'Created class: {school_class}')

    def create_admin_user(self):
        """Create admin user"""
        admin_user, created = User.objects.get_or_create(
            username='test_admin',
            defaults={
                'email': 'admin@school.com',
                'first_name': 'John',
                'last_name': 'Admin',
                'role': 'admin',
                'admin_id': 'ADM001',
                'is_verified': True,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {admin_user}'))
        else:
            self.stdout.write(f'Admin user already exists: {admin_user}')

    def create_teacher_users(self):
        """Create teacher users"""
        teachers_data = [
            {
                'username': 'test_teacher1',
                'email': 'teacher1@school.com',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'teacher_id': 'TCH001',
                'phone': '+263771234567',
            },
            {
                'username': 'test_teacher2',
                'email': 'teacher2@school.com',
                'first_name': 'Michael',
                'last_name': 'Brown',
                'teacher_id': 'TCH002',
                'phone': '+263771234568',
            },
            {
                'username': 'test_teacher3',
                'email': 'teacher3@school.com',
                'first_name': 'Emily',
                'last_name': 'Davis',
                'teacher_id': 'TCH003',
                'phone': '+263771234569',
            },
        ]
        
        for teacher_data in teachers_data:
            teacher, created = User.objects.get_or_create(
                username=teacher_data['username'],
                defaults={
                    **teacher_data,
                    'role': 'teacher',
                    'is_verified': True,
                }
            )
            
            if created:
                teacher.set_password('teacher123')
                teacher.save()
                self.stdout.write(self.style.SUCCESS(f'Created teacher: {teacher}'))
            else:
                self.stdout.write(f'Teacher already exists: {teacher}')

    def create_student_users(self):
        """Create student users"""
        students_data = [
            {
                'username': 'test_student1',
                'email': 'student1@school.com',
                'first_name': 'Alice',
                'last_name': 'Smith',
                'student_id': 'STU001',
                'phone': '+263771234570',
            },
            {
                'username': 'test_student2',
                'email': 'student2@school.com',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'student_id': 'STU002',
                'phone': '+263771234571',
            },
            {
                'username': 'test_student3',
                'email': 'student3@school.com',
                'first_name': 'Carol',
                'last_name': 'Taylor',
                'student_id': 'STU003',
                'phone': '+263771234572',
            },
            {
                'username': 'test_student4',
                'email': 'student4@school.com',
                'first_name': 'David',
                'last_name': 'Anderson',
                'student_id': 'STU004',
                'phone': '+263771234573',
            },
        ]
        
        for student_data in students_data:
            student, created = User.objects.get_or_create(
                username=student_data['username'],
                defaults={
                    **student_data,
                    'role': 'student',
                    'is_verified': True,
                }
            )
            
            if created:
                student.set_password('student123')
                student.save()
                self.stdout.write(self.style.SUCCESS(f'Created student: {student}'))
            else:
                self.stdout.write(f'Student already exists: {student}')

    def create_staff_users(self):
        """Create staff users"""
        staff_data = [
            {
                'username': 'test_staff1',
                'email': 'staff1@school.com',
                'first_name': 'Robert',
                'last_name': 'Miller',
                'phone': '+263771234574',
                'department': 'Administration',
                'staff_id': 'STF001',
            },
            {
                'username': 'test_staff2',
                'email': 'staff2@school.com',
                'first_name': 'Lisa',
                'last_name': 'Garcia',
                'phone': '+263771234575',
                'department': 'Finance',
                'staff_id': 'STF002',
            },
        ]
        
        for staff_info in staff_data:
            staff_user, created = User.objects.get_or_create(
                username=staff_info['username'],
                defaults={
                    'email': staff_info['email'],
                    'first_name': staff_info['first_name'],
                    'last_name': staff_info['last_name'],
                    'phone': staff_info['phone'],
                    'role': 'staff',
                    'is_verified': True,
                }
            )
            
            if created:
                staff_user.set_password('staff123')
                staff_user.save()
                
                # Create Staff profile
                staff_profile, created = Staff.objects.get_or_create(
                    user=staff_user,
                    defaults={
                        'staff_id': staff_info['staff_id'],
                        'department': staff_info['department'],
                        'hire_date': date.today(),
                        'is_active': True,
                    }
                )
                
                if created:
                    # Assign to main campus
                    main_campus = Location.objects.get(code='MAIN')
                    staff_profile.assigned_locations.add(main_campus)
                    
                self.stdout.write(self.style.SUCCESS(f'Created staff: {staff_user}'))
            else:
                self.stdout.write(f'Staff already exists: {staff_user}')

    def create_parent_users(self):
        """Create parent users"""
        parents_data = [
            {
                'username': 'test_parent1',
                'email': 'parent1@school.com',
                'first_name': 'Jennifer',
                'last_name': 'Martinez',
                'parent_id': 'PAR001',
                'phone': '+263771234576',
            },
            {
                'username': 'test_parent2',
                'email': 'parent2@school.com',
                'first_name': 'William',
                'last_name': 'Rodriguez',
                'parent_id': 'PAR002',
                'phone': '+263771234577',
            },
        ]
        
        for parent_data in parents_data:
            parent, created = User.objects.get_or_create(
                username=parent_data['username'],
                defaults={
                    **parent_data,
                    'role': 'parent',
                    'is_verified': True,
                }
            )
            
            if created:
                parent.set_password('parent123')
                parent.save()
                self.stdout.write(self.style.SUCCESS(f'Created parent: {parent}'))
            else:
                self.stdout.write(f'Parent already exists: {parent}')

    def display_user_credentials(self):
        """Display all created user credentials"""
        self.stdout.write('\n' + '='*50)
        self.stdout.write('TEST USER CREDENTIALS')
        self.stdout.write('='*50)
        
        roles = ['admin', 'teacher', 'student', 'staff', 'parent']
        passwords = {
            'admin': 'admin123',
            'teacher': 'teacher123', 
            'student': 'student123',
            'staff': 'staff123',
            'parent': 'parent123'
        }
        
        for role in roles:
            users = User.objects.filter(role=role, username__startswith='test_')
            if users.exists():
                self.stdout.write(f'\n{role.upper()} USERS:')
                for user in users:
                    role_id = getattr(user, f'{role}_id', 'N/A')
                    self.stdout.write(f'  Username: {user.username}')
                    self.stdout.write(f'  Email: {user.email}')
                    self.stdout.write(f'  {role.title()} ID: {role_id}')
                    self.stdout.write(f'  Password: {passwords[role]}')
                    self.stdout.write('  ---')
        
        self.stdout.write('\n' + '='*50)
