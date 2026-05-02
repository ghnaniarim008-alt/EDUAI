from rest_framework import serializers
from django.contrib.auth.models import User
from .models import TeacherProfile, AdministrationProfile, StudentProfile, Pdf, Session
from rest_framework import serializers
from .models import Pdf
from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Session
from rest_framework import serializers
from .models import Homework
from rest_framework import serializers
from .models import StudentHomeworkAnswers
from rest_framework import serializers
from .models import Exercise
from rest_framework import serializers
from .models import StudentInSessionExerciseAnswer



class TeacherProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), write_only=True)

    class Meta:
        model = TeacherProfile
        fields = ['user', 'niveau', 'subject']

    def create(self, validated_data):
        user_id = validated_data.pop('user').id
        user_instance = User.objects.get(id=user_id)
        teacher_profile = TeacherProfile.objects.create(user=user_instance, **validated_data)
        return teacher_profile

    def get_user(self, obj):
      user = obj.user
      return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'niveau': obj.niveau,
        'subject': obj.subject
      }

class AdministrationProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdministrationProfile
        fields = []

class StudentProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), write_only=True)

    class Meta:
        model = StudentProfile
        fields = ['user', 'niveau']

    def create(self, validated_data):
        user_id = validated_data.pop('user').id
        user_instance = User.objects.get(id=user_id)
        student_profile = StudentProfile.objects.create(user=user_instance, **validated_data)
        return student_profile

class UserSerializer(serializers.ModelSerializer):
    teacher_profile = TeacherProfileSerializer(source='teacherprofile', read_only=True)
    administration_profile = AdministrationProfileSerializer(source='administrationprofile', read_only=True)
    student_profile = StudentProfileSerializer(source='studentprofile', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name', 'teacher_profile',
                  'administration_profile', 'student_profile']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
        }

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        first_name = validated_data.pop('first_name', '')
        last_name = validated_data.pop('last_name', '')
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        return user






class PdfSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    subject = serializers.CharField(max_length=100)
    niveau = serializers.CharField(max_length=50)

    class Meta:
        model = Pdf
        fields = ['id','user', 'title', 'pdf_file', 'subject', 'niveau']

    def create(self, validated_data):
        user = validated_data['user']
        subject = validated_data['subject']
        niveau = validated_data['niveau']

        pdf = Pdf.objects.create(
            user=user,
            title=validated_data['title'],
            pdf_file=validated_data['pdf_file'],
            subject=subject,
            niveau=niveau
        )

        return pdf





class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ['id', 'teacher', 'subject', 'niveau', 'date', 'start_time', 'end_time', 'pdfs']




class StudentHomeworkAnswersSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentHomeworkAnswers
        fields = ['id', 'homework', 'student', 'answer_text', 'submission_time', 'evaluation_mark', 'feedback']


class HomeworkSerializer(serializers.ModelSerializer):

  student_homework_answers = StudentHomeworkAnswersSerializer(many=True, read_only=True)

  class Meta:
    model = Homework
    fields = ['id', 'session', 'created_by', 'created_at', 'title', 'question_text', 'source_text',
              'correct_answer_text', 'student_homework_answers']





class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise



        fields = ['id', 'session', 'created_by', 'created_at', 'question_text', 'duration']





class StudentInSessionExerciseAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentInSessionExerciseAnswer
        fields = ['id', 'exercise', 'student', 'answer_text', 'evaluation','created_at']
