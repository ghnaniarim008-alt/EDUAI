from django.utils import timezone
from django.db import models
from django.contrib.auth.models import User


class Pdf(models.Model):
    title = models.CharField(max_length=255)
    pdf_file = models.FileField(upload_to='pdfs/')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100,default='default')
    niveau = models.CharField(max_length=50,default='default')

    def __str__(self):
        return self.title


class TeacherProfile(models.Model):
    user = models.OneToOneField(User, related_name='teacher_profile', on_delete=models.CASCADE)
    niveau = models.CharField(max_length=10, choices=[
        ('7eme', '7eme'),
        ('8eme', '8eme'),
        ('9eme', '9eme'),
    ])
    subject = models.CharField(max_length=100)

    def __str__(self):
        return self.user.username

class AdministrationProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    niveau = models.CharField(max_length=10, choices=[
        ('7eme', '7eme'),
        ('8eme', '8eme'),
        ('9eme', '9eme'),
    ])

    def __str__(self):
        return self.user.username


class Session(models.Model):
  teacher = models.ForeignKey(User, on_delete=models.CASCADE)
  subject = models.CharField(max_length=100)
  niveau = models.CharField(max_length=10, choices=[
    ('7eme', '7eme'),
    ('8eme', '8eme'),
    ('9eme', '9eme'),
  ])
  date = models.DateField()
  start_time = models.TimeField(default='09:00:00')
  end_time = models.TimeField(default='10:00:00')
  pdfs = models.ManyToManyField('Pdf', related_name='sessions', blank=True)

  def __str__(self):
    return f"{self.teacher.username}'s session on {self.date}"





class Homework(models.Model):
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    question_text = models.TextField()
    source_text = models.TextField()
    correct_answer_text = models.TextField()

    def __str__(self):
        return self.title





class StudentHomeworkAnswers(models.Model):
    homework = models.ForeignKey(Homework, related_name='answers', on_delete=models.CASCADE)
    student = models.ForeignKey(User, related_name='homework_answers', on_delete=models.CASCADE)
    answer_text = models.TextField()
    submission_time = models.DateTimeField(auto_now_add=True)
    evaluation_mark = models.PositiveIntegerField(default=0)
    feedback = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.student.username}'s answer to {self.homework.title}"



class Exercise(models.Model):
    session = models.ForeignKey('Session', on_delete=models.CASCADE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    question_text = models.TextField()

    duration = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.question_text



class StudentInSessionExerciseAnswer(models.Model):
    exercise = models.ForeignKey(Exercise, related_name='student_answers', on_delete=models.CASCADE)
    student = models.ForeignKey(User, related_name='session_exercise_answers', on_delete=models.CASCADE)
    answer_text = models.TextField()
    evaluation = models.CharField(max_length=255, null=True, blank=True, default=None)
    created_at = models.DateTimeField(default=timezone.now)


    def __str__(self):
      return f"{self.student.username}'s answer to Exercise {self.exercise.id}"


