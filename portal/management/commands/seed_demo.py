"""Populate the database with consistent demo data for local testing and viva demos."""
import datetime
from decimal import Decimal
import os
import shutil

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from portal.models import (
    Application,
    Company,
    CompanyContact,
    Department,
    Internship,
    InternshipSkill,
    Interview,
    Offer,
    Placement,
    Program,
    Resume,
    Skill,
    Student,
    StudentSkill,
)
from portal.services import (
    create_placement_for_offer,
    ensure_canonical_statuses,
    respond_to_offer,
    submit_application,
    update_application_status,
)


class Command(BaseCommand):
    help = 'Seed realistic demo data compatible with the current 16-table ICMS schema.'

    def handle(self, *args, **options):
        today = datetime.date.today()
        User = get_user_model()

        with transaction.atomic():
            ensure_canonical_statuses()

            # 1. Departments
            dept_specs = [
                ('CS', 'Computer Science'),
                ('SE', 'Software Engineering'),
                ('AI', 'Artificial Intelligence'),
                ('DS', 'Data Science'),
            ]
            departments = {}
            for code, name in dept_specs:
                dept, _ = Department.objects.get_or_create(
                    department_code=code,
                    defaults={'department_name': name},
                )
                departments[code] = dept

            # 2. Programs
            prog_specs = [
                ('BSCS', 'BS Computer Science', 'CS', 'BACHELORS', Decimal('4.0')),
                ('BSSE', 'BS Software Engineering', 'SE', 'BACHELORS', Decimal('4.0')),
                ('BSAI', 'BS Artificial Intelligence', 'AI', 'BACHELORS', Decimal('4.0')),
                ('BSDS', 'BS Data Science', 'DS', 'BACHELORS', Decimal('4.0')),
            ]
            programs = {}
            for p_code, p_name, d_code, level, years in prog_specs:
                prog, _ = Program.objects.get_or_create(
                    program_code=p_code,
                    defaults={
                        'department': departments[d_code],
                        'program_name': p_name,
                        'degree_level': level,
                        'duration_years': years,
                    },
                )
                programs[p_code] = prog

            # 3. Skills
            skill_specs = [
                ('Python', 'LANGUAGE'),
                ('SQL', 'LANGUAGE'),
                ('Django', 'TECHNICAL'),
                ('Oracle Database', 'TOOL'),
                ('JavaScript', 'LANGUAGE'),
                ('Git', 'TOOL'),
                ('Communication', 'SOFT'),
                ('Data Analysis', 'DOMAIN'),
            ]
            skills = {}
            for s_name, s_cat in skill_specs:
                skill, _ = Skill.objects.get_or_create(
                    name=s_name,
                    defaults={'skill_category': s_cat},
                )
                skills[s_name] = skill

            # 4. Demo Students + linked User accounts
            student_specs = [
                ('BCSF25M501', 'Ali', 'Hassan', 'BSCS', Decimal('3.72'), 6),
                ('BCSF25M502', 'Fatima', 'Zahra', 'BSSE', Decimal('3.58'), 6),
                ('BCSF25M503', 'Usman', 'Khan', 'BSAI', Decimal('3.35'), 6),
                ('BCSF25M504', 'Zainab', 'Tariq', 'BSDS', Decimal('3.81'), 7),
                ('BCSF25M505', 'Bilal', 'Ahmed', 'BSCS', Decimal('2.95'), 5),
            ]
            students = []
            for roll, fn, ln, p_code, cgpa, sem in student_specs:
                email = f'{roll.lower()}@student.demo.edu'
                user, created = User.objects.get_or_create(
                    username=roll,
                    defaults={'email': email, 'first_name': fn, 'last_name': ln},
                )
                if created:
                    user.set_password('StudentDemo123!')
                    user.save()

                student, _ = Student.objects.get_or_create(
                    roll_no=roll,
                    defaults={
                        'user': user,
                        'name': f'{fn} {ln}',
                        'first_name': fn,
                        'last_name': ln,
                        'email': email,
                        'phone': '03001234567',
                        'current_semester': sem,
                        'cgpa': cgpa,
                        'enrollment_year': 2023,
                        'graduation_year': 2027,
                        'program': programs[p_code],
                    },
                )
                students.append(student)

            # Student skills
            skill_assignments = [
                (0, [('Python', 'ADVANCED', '2.0'), ('Django', 'INTERMEDIATE', '1.0'), ('SQL', 'ADVANCED', '1.5')]),
                (1, [('Python', 'INTERMEDIATE', '1.5'), ('JavaScript', 'ADVANCED', '2.0'), ('Git', 'INTERMEDIATE', '1.0')]),
                (2, [('Python', 'ADVANCED', '2.0'), ('Data Analysis', 'INTERMEDIATE', '1.0'), ('SQL', 'INTERMEDIATE', '1.0')]),
                (3, [('Oracle Database', 'ADVANCED', '1.5'), ('SQL', 'EXPERT', '2.5'), ('Data Analysis', 'ADVANCED', '2.0')]),
                (4, [('Python', 'BEGINNER', '0.5'), ('Communication', 'ADVANCED', '2.0')]),
            ]
            for idx, items in skill_assignments:
                for sk_name, prof, yrs in items:
                    StudentSkill.objects.get_or_create(
                        student=students[idx],
                        skill=skills[sk_name],
                        defaults={'proficiency': prof, 'years_experience': Decimal(yrs)},
                    )

            # 5. Companies & Contacts
            company_specs = [
                ('TechNest Solutions', 'Software Engineering', 'careers@technest.demo', 'Lahore', '51-200', 'Sara Malik', 'HR Lead', 'sara@technest.demo'),
                ('DataBridge Systems', 'Data Analytics', 'talent@databridge.demo', 'Islamabad', '201-1000', 'Omar Raza', 'Hiring Manager', 'omar@databridge.demo'),
                ('CloudSphere Inc.', 'Cloud Computing', 'jobs@cloudsphere.demo', 'Karachi', '201-1000', 'Nadia Sheikh', 'Tech Recruiter', 'nadia@cloudsphere.demo'),
                ('FinEdge Technologies', 'Fintech', 'hr@finedge.demo', 'Lahore', '1-50', 'Hamza Farooq', 'Engineering Lead', 'hamza@finedge.demo'),
            ]
            companies = []
            contacts = []
            for c_name, ind, c_email, loc, size, p_name, desig, p_email in company_specs:
                comp, _ = Company.objects.get_or_create(
                    name=c_name,
                    defaults={
                        'industry': ind,
                        'company_email': c_email,
                        'website': f'https://{c_name.lower().replace(" ", "").replace(".", "")}.example.com',
                        'location': loc,
                        'address': f'{loc}, Pakistan',
                        'company_size': size,
                    },
                )
                contact, _ = CompanyContact.objects.get_or_create(
                    company=comp,
                    email=p_email,
                    defaults={
                        'person_name': p_name,
                        'designation': desig,
                        'phone': '03009876543',
                    },
                )
                companies.append(comp)
                contacts.append(contact)

            # 6. Internships & Required Skills
            internship_specs = [
                (0, 'Backend Django Intern', 'FULL_TIME', 'Lahore', 'HYBRID', Decimal('35000'), 3, 2, Decimal('3.00'), 30, 45, [('Python', 'HIGH', 'Y'), ('Django', 'HIGH', 'Y'), ('SQL', 'MEDIUM', 'N')]),
                (1, 'Oracle Database Intern', 'FULL_TIME', 'Islamabad', 'ONSITE', Decimal('30000'), 3, 2, Decimal('3.10'), 25, 40, [('SQL', 'HIGH', 'Y'), ('Oracle Database', 'HIGH', 'Y'), ('Data Analysis', 'MEDIUM', 'N')]),
                (2, 'Full Stack Web Intern', 'PART_TIME', 'Remote', 'REMOTE', Decimal('25000'), 4, 3, Decimal('2.80'), 35, 50, [('JavaScript', 'HIGH', 'Y'), ('Python', 'MEDIUM', 'N'), ('Git', 'LOW', 'N')]),
                (3, 'Data Analytics Intern', 'FULL_TIME', 'Lahore', 'ONSITE', Decimal('40000'), 3, 1, Decimal('3.20'), 20, 35, [('Python', 'HIGH', 'Y'), ('Data Analysis', 'HIGH', 'Y'), ('SQL', 'HIGH', 'Y')]),
            ]
            internships = []
            for c_idx, title, itype, loc, mode, stip, dur, pos, min_cgpa, dl_days, st_days, req_skills in internship_specs:
                deadline = today + datetime.timedelta(days=dl_days)
                start_date = today + datetime.timedelta(days=st_days)
                ip, _ = Internship.objects.get_or_create(
                    company=companies[c_idx],
                    title=title,
                    defaults={
                        'contact': contacts[c_idx],
                        'description': f'{title} working with engineering mentors on production deliverables.',
                        'internship_type': itype,
                        'location': loc,
                        'work_mode': mode,
                        'stipend': stip,
                        'duration_months': dur,
                        'available_positions': pos,
                        'minimum_cgpa': min_cgpa,
                        'deadline': deadline,
                        'start_date': start_date,
                        'status': 'OPEN',
                    },
                )
                for sk_name, imp, mand in req_skills:
                    InternshipSkill.objects.get_or_create(
                        internship=ip,
                        skill=skills[sk_name],
                        defaults={'importance_level': imp, 'is_mandatory': mand},
                    )
                internships.append(ip)

            # 7. Resumes (copy sample PDFs from fake_resumes if present)
            fake_dir = os.path.join(settings.BASE_DIR, 'fake_resumes')
            media_resumes = os.path.join(settings.MEDIA_ROOT, 'resumes')
            os.makedirs(media_resumes, exist_ok=True)
            pdf_files = sorted(f for f in os.listdir(fake_dir) if f.lower().endswith('.pdf')) if os.path.isdir(fake_dir) else []

            resumes = []
            for i, student in enumerate(students):
                if pdf_files:
                    fname = pdf_files[i % len(pdf_files)]
                    dest_name = f'{student.roll_no.lower()}_{fname}'
                    shutil.copy(os.path.join(fake_dir, fname), os.path.join(media_resumes, dest_name))
                    file_rel = f'resumes/{dest_name}'
                else:
                    file_rel = f'resumes/{student.roll_no.lower()}_resume.pdf'
                res, _ = Resume.objects.get_or_create(
                    student=student,
                    title=f'{student.first_name} CV',
                    defaults={'file': file_rel},
                )
                resumes.append(res)

            # 8. Sample Applications, Interviews, Offer & Placement
            # Application 1: full pipeline through Placement
            app1 = Application.objects.filter(student=students[0], internship=internships[0]).first()
            if app1 is None:
                app1 = submit_application(
                    student=students[0],
                    internship=internships[0],
                    resume=resumes[0],
                    cover_letter='Passionate about Python and Django backend systems.',
                )
                update_application_status(app1, 'SHORTLISTED', note='Strong Django & SQL background.')
                update_application_status(app1, 'INTERVIEWED', note='Technical interview completed.')
                Interview.objects.get_or_create(
                    application=app1,
                    interview_round=1,
                    defaults={
                        'interview_date': timezone.now() + datetime.timedelta(days=2),
                        'mode': 'ONLINE',
                        'interviewer_name': 'Sara Malik',
                        'interviewer_email': 'sara@technest.demo',
                        'result': 'PASSED',
                        'feedback': 'Solid understanding of relational databases and Django ORM.',
                    },
                )
                update_application_status(app1, 'OFFERED', note='Offer issued after interview.')
                offer1, _ = Offer.objects.get_or_create(
                    application=app1,
                    defaults={
                        'stipend': internships[0].stipend,
                        'offered_duration': internships[0].duration_months,
                        'joining_date': today + datetime.timedelta(days=45),
                        'offer_expiry_date': today + datetime.timedelta(days=10),
                    },
                )
                respond_to_offer(offer1, 'ACCEPTED')
                create_placement_for_offer(
                    offer=offer1,
                    start_date=today + datetime.timedelta(days=45),
                    status='UPCOMING',
                )

            # Application 2: Shortlisted + pending interview
            app2 = Application.objects.filter(student=students[3], internship=internships[1]).first()
            if app2 is None:
                app2 = submit_application(
                    student=students[3],
                    internship=internships[1],
                    resume=resumes[3],
                    cover_letter='Experienced with Oracle SQL and analytics.',
                )
                update_application_status(app2, 'SHORTLISTED', note='High CGPA and Oracle skills match.')
                Interview.objects.get_or_create(
                    application=app2,
                    interview_round=1,
                    defaults={
                        'interview_date': timezone.now() + datetime.timedelta(days=5),
                        'mode': 'ONSITE',
                        'interview_location': 'Islamabad Office',
                        'interviewer_name': 'Omar Raza',
                        'result': 'PENDING',
                    },
                )

            # Application 3: Submitted
            if not Application.objects.filter(student=students[1], internship=internships[2]).exists():
                submit_application(
                    student=students[1],
                    internship=internships[2],
                    resume=resumes[1],
                    cover_letter='Interested in remote full-stack web internship.',
                )

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete: {Department.objects.count()} depts, '
            f'{Program.objects.count()} programs, {Student.objects.count()} students, '
            f'{Company.objects.count()} companies, {Internship.objects.count()} internships, '
            f'{Application.objects.count()} applications, {Placement.objects.count()} placements.'
        ))
