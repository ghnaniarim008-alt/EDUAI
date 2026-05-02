from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import TeacherProfile, AdministrationProfile, StudentProfile, Session, Pdf, StudentHomeworkAnswers
from .models import Session
from .models import Homework
from .models import StudentHomeworkAnswers
from .models import Exercise
from django.contrib import admin
from .models import StudentInSessionExerciseAnswer



class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

class TeacherProfileInline(admin.StackedInline):
    model = TeacherProfile
    can_delete = False
    verbose_name_plural = 'Teacher Profile'

class AdministrationProfileInline(admin.StackedInline):
    model = AdministrationProfile
    can_delete = False
    verbose_name_plural = 'Administration Profile'

class StudentProfileInline(admin.StackedInline):
    model = StudentProfile
    can_delete = False
    verbose_name_plural = 'Student Profile'

class SessionInline(admin.TabularInline):
    model = Session
    extra = 0

@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    pass

@admin.register(AdministrationProfile)
class AdministrationProfileAdmin(admin.ModelAdmin):
    pass

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    pass


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'teacher', 'subject', 'niveau', 'date', 'start_time', 'end_time', 'display_pdfs')

    def display_pdfs(self, obj):
        pdf_ids = ", ".join(str(pdf.id) for pdf in obj.pdfs.all())
        return f"{pdf_ids}"

    display_pdfs.short_description = "PDFs"


@admin.register(Pdf)
class PdfAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'subject', 'niveau')



class HomeworkAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'created_by', 'session', 'created_at')
    list_display_links = ('id', 'title')

admin.site.register(Homework, HomeworkAdmin)


@admin.register(StudentHomeworkAnswers)
class StudentHomeworkAnswersAdmin(admin.ModelAdmin):
    list_display = ('id', 'homework_title', 'student_username', 'answer_text', 'submission_time', 'evaluation_mark', 'feedback')

    def homework_title(self, obj):
        return obj.homework.title

    def student_username(self, obj):
        return obj.student.username

    homework_title.short_description = 'Homework Title'
    student_username.short_description = 'Student Username'


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['question_text', 'created_by__username']


class StudentInSessionExerciseAnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'exercise', 'student', 'answer_text', 'evaluation')
    list_filter = ('exercise', 'student', 'evaluation')
    search_fields = ('exercise__question_text', 'student__username')

admin.site.register(StudentInSessionExerciseAnswer, StudentInSessionExerciseAnswerAdmin)
