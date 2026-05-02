from django.contrib.auth import authenticate, login, logout
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import  AdministrationProfile
from .serializers import  TeacherProfileSerializer, AdministrationProfileSerializer, StudentProfileSerializer
from .models import Pdf
from .serializers import PdfSerializer
from django.http import Http404
from .serializers import SessionSerializer
from .models import TeacherProfile
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from django.utils import timezone
from .models import Homework, StudentHomeworkAnswers
from .serializers import HomeworkSerializer, StudentHomeworkAnswersSerializer
from datetime import datetime
from .models import Exercise, Session
from .serializers import ExerciseSerializer
from datetime import timedelta
from .models import StudentInSessionExerciseAnswer
from .serializers import StudentInSessionExerciseAnswerSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth.models import User
from .models import StudentProfile
from .serializers import UserSerializer

import logging

logger = logging.getLogger(__name__)


class UserCreate(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        print(request.data)
        account_type = request.data.get('account_type')

        if account_type not in ['teacher', 'student']:
            return Response({"error": "Invalid account type"}, status=status.HTTP_400_BAD_REQUEST)

        common_data = {
            'username': request.data.get('username'),
            'email': request.data.get('email'),
            'password': request.data.get('password'),
            'first_name': request.data.get('first_name'),
            'last_name': request.data.get('last_name'),
        }

        user_serializer = UserSerializer(data=common_data)
        if user_serializer.is_valid():
            user = user_serializer.save()

            if account_type == 'student':
                student_data = {
                    'user': user.id,
                    'niveau': request.data.get('niveau')
                }
                student_serializer = StudentProfileSerializer(data=student_data)
                if student_serializer.is_valid():
                    student_serializer.save()
                else:
                    print("Student Profile Serializer Errors:", student_serializer.errors)
                    return Response(student_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            elif account_type == 'teacher':
                teacher_data = {
                    'user': user.id,
                    'niveau': request.data.get('niveau'),
                    'subject': request.data.get('subject')
                }
                teacher_serializer = TeacherProfileSerializer(data=teacher_data)
                if teacher_serializer.is_valid():
                    teacher_serializer.save()
                else:
                    print("Teacher Profile Serializer Errors:", teacher_serializer.errors)
                    return Response(teacher_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            return Response(user_serializer.data, status=status.HTTP_201_CREATED)
        print('user_serializer.errors',user_serializer.errors)
        return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        print('login',username,password)

        if not username or not password:
            return Response({"error": "Please provide both username and password"}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            category = None

            if hasattr(user, 'teacher_profile'):
                category = 'Teacher'
            elif hasattr(user, 'administrationprofile'):
                category = 'Administration'
            elif hasattr(user, 'studentprofile'):
                category = 'Student'

            if category:
                response_data = {
                    "message": "User logged in successfully",
                    "category": category,
                    "is_staff": user.is_staff
                }
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                error_message = "User profile not found"
                print("Error:", error_message)
                return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)
        else:
            error_message = "Invalid username or password"
            print("Error:", error_message)
            return Response({"error": error_message}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        logout(request)
        return Response({"message": "User logged out successfully"}, status=status.HTTP_200_OK)



























class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        profile_data = {}

        try:
            teacher_profile = TeacherProfile.objects.get(user=user)
            teacher_serializer = TeacherProfileSerializer(teacher_profile)
            profile_data['teacher_profile'] = teacher_serializer.data
        except TeacherProfile.DoesNotExist:
            pass

        try:
            administration_profile = AdministrationProfile.objects.get(user=user)
            administration_serializer = AdministrationProfileSerializer(administration_profile)
            profile_data['administration_profile'] = administration_serializer.data
        except AdministrationProfile.DoesNotExist:
            pass

        try:
            student_profile = StudentProfile.objects.get(user=user)
            student_serializer = StudentProfileSerializer(student_profile)
            profile_data['student_profile'] = student_serializer.data
        except StudentProfile.DoesNotExist:
            pass

        serializer = UserSerializer(user)
        data = serializer.data
        data.update(profile_data)

        return Response(data)


class TeacherPdfsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, format=None):
      user = request.user

      pdf_id = request.data.get('pdf_id')

      try:
        pdf = Pdf.objects.get(id=pdf_id, user=user)
        print(pdf)
      except Pdf.DoesNotExist:
        return Response({"message": "PDF not found"}, status=status.HTTP_404_NOT_FOUND)

      pdf.delete()
      return Response({"message": "PDF deleted successfully"}, status=status.HTTP_204_NO_CONTENT)

    def get(self, request, format=None):
      user = request.user
      try:
        teacher_profile = TeacherProfile.objects.get(user=user)
      except TeacherProfile.DoesNotExist:
        raise Http404("Teacher profile not found")

      pdfs = Pdf.objects.filter(user=user)
      serializer = PdfSerializer(pdfs, many=True)

      return Response(serializer.data)

    def post(self, request, format=None):
        title = request.data.get('title')
        pdf_files = request.FILES.getlist('pdfs')
        user = request.user

        try:
            teacher_profile = TeacherProfile.objects.get(user=user)
        except TeacherProfile.DoesNotExist:
            return Response({"message": "Teacher profile not found"}, status=status.HTTP_404_NOT_FOUND)

        niveau = teacher_profile.niveau
        subject = teacher_profile.subject

        for pdf_file in pdf_files:
            pdf_data = {
                'user': user.id,
                'title': title,
                'pdf_file': pdf_file,
                'subject': subject,
                'niveau': niveau
            }
            serializer = PdfSerializer(data=pdf_data)
            if serializer.is_valid():
                serializer.save()
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "PDFs uploaded successfully"}, status=status.HTTP_201_CREATED)


class StudentsPdfsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
      try:

        pdfs = Pdf.objects.filter(niveau=request.user.studentprofile.niveau)
        serializer = PdfSerializer(pdfs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
      except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request, format=None):
      subject = request.data.get('subject')
      user = request.user

      niveau = user.studentprofile.niveau if hasattr(user, 'studentprofile') else None

      if not subject:
        return Response({'error': 'Subject not provided'}, status=status.HTTP_400_BAD_REQUEST)

      pdfs = Pdf.objects.filter(subject=subject, niveau=niveau)
      serializer = PdfSerializer(pdfs, many=True)


      return Response(serializer.data)






class AdministrationSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
      sessions = Session.objects.all()
      serializer = SessionSerializer(sessions, many=True)
      print(serializer.data)
      return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        print("Request data:", request.data)
        teacher_id  = request.data['teacher']
        print(teacher_id )
        teacher = User.objects.get(id=teacher_id)
        teacher_profile = TeacherProfileSerializer(teacher.teacher_profile).data
        print(teacher_profile)
        request.data['niveau'] = teacher_profile['niveau']
        request.data['subject'] = teacher_profile['subject']
        serializer = SessionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            print("Serializer errors:", serializer.errors)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TeacherSessionView(APIView):
  permission_classes = [permissions.IsAuthenticated]

  def get(self, request, *args, **kwargs):
    sessions = Session.objects.filter(teacher=request.user)
    serializer = SessionSerializer(sessions, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)

  def patch(self, request, session_id):
    try:
        session = Session.objects.get(pk=session_id)

        if session.teacher != request.user:
            return Response({'error': 'You do not have permission to modify this session.'},
                            status=status.HTTP_403_FORBIDDEN)

        new_pdf_ids = request.data.get('new_pdf_ids', [])
        pdf_ids = request.data.get('pdf_ids', [])
        print('patch',request.data)

        if new_pdf_ids:

            session.pdfs.add(*new_pdf_ids)
            return Response({'message': 'New PDFs added to session.'}, status=status.HTTP_200_OK)
        elif pdf_ids:

            session.pdfs.remove(*pdf_ids)
            return Response({'message': 'PDFs removed fromsession.'}, status=status.HTTP_204_NO_CONTENT)
        else:
            return Response({'error': 'No valid operation specified.'}, status=status.HTTP_400_BAD_REQUEST)

    except Session.DoesNotExist:
        return Response({'error': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)




class TeacherListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        teachers = User.objects.filter(teacher_profile__isnull=False)
        serializer = UserSerializer(teachers, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)




class StudentSessionView(APIView):
  permission_classes = [permissions.IsAuthenticated]

  def get(self, request, *args, **kwargs):

    sessions = Session.objects.filter(niveau=request.user.studentprofile.niveau)
    serializer = SessionSerializer(sessions, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)




class StudentCurrentSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        print('StudentCurrentSessionView')

        student = request.user.studentprofile


        current_time = datetime.now().time()
        current_date = datetime.now().date()


        current_session = Session.objects.filter(
            niveau=student.niveau,
            date=current_date,
            start_time__lte=current_time,
            end_time__gte=current_time
        ).first()


        serializer = SessionSerializer(current_session)

        return Response(serializer.data)


class TeacherCurrentSessionView(APIView):
  permission_classes = [permissions.IsAuthenticated]

  def get(self, request):
    print('TeacherCurrentSessionView')

    teacher = request.user.teacher_profile


    current_time = datetime.now().time()
    current_date = datetime.now().date()


    current_session = Session.objects.filter(
      teacher= request.user.id,
      niveau=teacher.niveau,
      date=current_date,
      start_time__lte=current_time,
      end_time__gte=current_time
    ).first()


    serializer = SessionSerializer(current_session)

    return Response(serializer.data)


llm = ChatOpenAI(model="gpt-3.5-turbo-0125", temperature=0, api_key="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", openai_organization="org-vtF387rIVdZi9FD0IZ258oOe")

def generate_question(template,context):

  prompt = PromptTemplate.from_template(template)
  llm_chain = prompt | llm
  result = llm_chain.invoke(context)

  return result


template_gen_question_eng = """Suggest a question about this context: {context}
Question: """
template_gen_question_fr = """Suggérez une question à propos de ce contexte : {context}
Question :  """
template_gen_question_ar = """اقترح سؤالاً عن هذا السياق: {context}
السؤال:"""


def generate_answer(template, context, question):
  prompt = PromptTemplate.from_template(template)
  llm_chain = prompt | llm
  result = llm_chain.invoke({'question': question, 'context': context})

  return result


template_gen_answer_eng = """Answer the following question ": {question}
based on this context: {context}
Answer: """

template_gen_answer_fr = """Répondez à la question suivante : {question}
basé sur ce contexte : {context}
Réponse : """

template_gen_answer_ar = """أجب عن السؤال التالي: {question}
بناءً على هذا السياق: {context}
الإجابة: """



class TeacherHomeworkView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        teacher = request.user.teacher_profile

        current_time = datetime.now().time()
        current_date = datetime.now().date()

        current_session = Session.objects.filter(
          teacher=request.user.id,
          niveau=teacher.niveau,
          date=current_date,
          start_time__lte=current_time,
          end_time__gte=current_time
        ).first()

        print('Current Session ID:', current_session.id)

        source_text = request.data.get('source_text', None)
        title = request.data.get('title', None)

        subject = request.user.teacher_profile.subject
        print('subject',subject)

        if subject=='Anglais':
          template_gen_question=template_gen_question_eng
          template_gen_answer=template_gen_answer_eng
        elif subject=='Français':
          template_gen_question=template_gen_question_fr
          template_gen_answer=template_gen_answer_fr
        else :
          template_gen_question=template_gen_question_ar
          template_gen_answer=template_gen_answer_ar


        AI_question = generate_question(template_gen_question, source_text)
        print('AI_question',AI_question)

        print(source_text)
        if not source_text:
            return Response({'error': 'Homework text is required.'}, status=400)


        question_text = AI_question.content




        correct_answer_text = generate_answer(template_gen_answer, source_text, question_text).content

        print('correct_answer_text',correct_answer_text)

        homework = Homework.objects.create(
            created_by=request.user,
            title = title,
            source_text=source_text,
            session=current_session,
            question_text = question_text,
            correct_answer_text = correct_answer_text
        )


        homework_serializer = HomeworkSerializer(homework)
        return Response(homework_serializer.data, status=201)

    def get(self, request, *args, **kwargs):

      teacher = request.user


      teacher_homework = Homework.objects.filter(created_by=teacher)


      serializer = HomeworkSerializer(teacher_homework, many=True)



      return Response(serializer.data)

    def delete(self, request, homework_id):
      try:
        homework = Homework.objects.get(pk=homework_id)
      except Homework.DoesNotExist:
        return Response({'error': 'Homework not found.'}, status=status.HTTP_404_NOT_FOUND)

      homework.delete()
      return Response({'message': 'Homework deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)



    def patch(self, request, homework_id):

      homework = self.get_object(homework_id)


      serializer = HomeworkSerializer(homework, data=request.data, partial=True)
      if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
      return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    def get_object(self, pk):
      try:
        return Homework.objects.get(pk=pk)
      except Homework.DoesNotExist:
        raise Http404




def generate_evaluation_mark(template,context,question,correct_answer,student_answer):

  prompt = PromptTemplate.from_template(template)
  llm_chain = prompt | llm
  result = llm_chain.invoke({'question':question,'context':context,'correct_answer':correct_answer,'student_answer':student_answer})

  return result


template_evaluation_ar = """
مهمتك أن تقيّم إجابة التلميذ حسب التدرّج النالي على معيار 100: تقييما صادقا
السؤال: {question}
بناءً على هذه المعطيات: {context}
الإجابة الصحيحة  :{correct_answer}
إجابة التلميذ:  {student_answer}
أجبني على شكل ملف json  مفاتيحه بالشكل التالي:
'درجة التقييم' كرقم و 'ملاحظة' تقيم فيها الإجابة
"""

template_evaluation_eng = """
Your task is to evaluate the student's answer based on the following scale of 100: provide an honest assessment.
Question: {question}
Based on this information: {context}
Correct answer: {correct_answer}
Student's answer: {student_answer}
Answer me in the form of a JSON file with the following keys:
'evaluation_score' as a number and 'comment' where you provide feedback on the answer
"""

template_evaluation_fr = """
Votre tâche consiste à évaluer la réponse de l'élève selon l'échelle suivante sur 100 : fournir une évaluation honnête.
Question : {question}
Basé sur ces informations : {context}
Réponse correcte : {correct_answer}
Réponse de l'élève : {student_answer}
Répondez-moi sous forme de fichier JSON avec les clés suivantes :
'évaluation_score' comme un nombre et 'commentaire' où vous fournissez des commentaires sur la réponse.
"""

import json

class StudentHomeworkView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):

      student = request.user


      student_niveau = student.studentprofile.niveau


      student_sessions = Session.objects.filter(niveau=student_niveau)


      student_homework = Homework.objects.filter(session__in=student_sessions)


      serialized_homework = []
      for homework in student_homework:

        previous_answers = StudentHomeworkAnswers.objects.filter(homework=homework, student=student)

        previous_answers_data = StudentHomeworkAnswersSerializer(previous_answers, many=True).data


        homework_data = HomeworkSerializer(homework).data

        homework_data['previous_answers'] = previous_answers_data

        serialized_homework.append(homework_data)


      return Response(serialized_homework)

    def post(self, request, *args, **kwargs):
      print('request.data',request.data)
      request.data['student'] = request.user.id
      student_answer = request.data['answer_text']




      homework = request.data['homework']

      student_homework = Homework.objects.get(id=homework)
      homework_serializer  = HomeworkSerializer(student_homework)
      session_id = homework_serializer.data['session']

      current_session = Session.objects.get(id=session_id)
      current_session_serializer = SessionSerializer(current_session)
      subject = current_session_serializer.data['subject']

      print('subject',subject)

      if subject == 'Anglais':
        template_evaluation = template_evaluation_eng
        evaluation_mark_key = 'evaluation_score'
        feedback_key = 'comment'
      elif subject == 'Français':
        template_evaluation = template_evaluation_fr
        evaluation_mark_key = 'évaluation_score'
        feedback_key = 'commentaire'
      else:
        template_evaluation = template_evaluation_ar
        evaluation_mark_key = 'درجة التقييم'
        feedback_key = 'ملاحظة'

      question_text = homework_serializer.data['question_text']
      source_text = homework_serializer.data['source_text']
      correct_answer_text = homework_serializer.data['correct_answer_text']



      evaluation_chatgpt = generate_evaluation_mark(template_evaluation, source_text, question_text, correct_answer_text, student_answer)
      print('evaluation_chatgpt',evaluation_chatgpt)
      data = json.loads(evaluation_chatgpt.content)
      print('data',data)




      evaluation_mark = data[evaluation_mark_key]


      feedback = data[feedback_key]


      request.data['evaluation_mark'] = evaluation_mark
      request.data['feedback'] = feedback



      serializer = StudentHomeworkAnswersSerializer(data=request.data)
      if serializer.is_valid():
        serializer.save(student=request.user)
        response_data = serializer.data
        response_data['correct_answer_model'] = 'correct_answer_text'

        return Response(response_data, status=201)
      print("Serializer errors:", serializer.errors)
      return Response(serializer.errors, status=400)


class TeacherHomeworkStudentAnswersView(APIView):

  def get(self, request, *args, **kwargs):

    teacher = request.user


    teacher_homework = Homework.objects.filter(created_by=teacher)


    serializer = HomeworkSerializer(teacher_homework, many=True)


    data_with_answers = []
    for homework in serializer.data:

      student_answers = StudentHomeworkAnswers.objects.filter(homework=homework['id'])


      student_answers_data = StudentHomeworkAnswersSerializer(student_answers, many=True).data


      for answer in student_answers_data:
        student_id = answer['student']
        student = User.objects.get(pk=student_id)
        answer['student_username'] = student.username
        answer['student_first_name'] = student.first_name
        answer['student_last_name'] = student.last_name


      homework['student_answers'] = student_answers_data
      data_with_answers.append(homework)



    return Response(data_with_answers)


class StudentInSessionExerciseAnswerView(APIView):
  permission_classes = [permissions.IsAuthenticated]

  def post(self, request, *args, **kwargs):
    student = request.user.studentprofile

    current_time = datetime.now().time()
    current_date = datetime.now().date()


    current_session = Session.objects.filter(
      niveau=student.niveau,
      date=current_date,
      start_time__lte=current_time,
      end_time__gte=current_time
    ).first()

    if current_session:
      print('current_session.id', current_session.id)
      exercise = Exercise.objects.filter(session=current_session).last()
      print('Exercise ID:', exercise.id)

      student_answers = StudentInSessionExerciseAnswer.objects.filter(
        exercise=exercise,
        student=request.user
      )
      print('Student Answers:', student_answers)


      student_answer_exists = student_answers.exists()
      print('Student answer exists:', student_answer_exists)

      if student_answer_exists:
        return Response({'error': 'You have already answered this exercise.'}, status=status.HTTP_400_BAD_REQUEST)
      else:
        request.data['student'] = request.user.id
        serializer = StudentInSessionExerciseAnswerSerializer(data=request.data)
        if serializer.is_valid():
          serializer.save()
          return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
          print(serializer.errors)
          return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    else:
      return Response({'error': 'No active session found.'}, status=status.HTTP_404_NOT_FOUND)




class StudentInSessionExerciseListView(APIView):

    def get(self, request, *args, **kwargs):

        student = request.user.studentprofile

        current_time = datetime.now().time()
        current_date = datetime.now().date()


        current_session = Session.objects.filter(
            niveau=student.niveau,
            date=current_date,
            start_time__lte=current_time,
            end_time__gte=current_time
        ).first()

        if current_session:
            print('current_session yes')

            exercises = Exercise.objects.filter(session=current_session)

            if exercises.exists():

                latest_exercise = exercises.latest('created_at')


                serialized_exercise = ExerciseSerializer(latest_exercise).data


                return Response(serialized_exercise)
            else:

                return Response([], status=status.HTTP_200_OK)
        else:
            print('current_session no')

            return Response([], status=status.HTTP_200_OK)




class TeacherInSessionExerciseView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):

        print("Incoming request data:", request.data)

        teacher = request.user.teacher_profile
        current_time = (timezone.now()+timedelta(hours=1)).time()
        current_date = timezone.now().date()


        print("Current time:", current_time)
        print("Current date:", current_date)
        print(teacher.niveau)

        current_session = Session.objects.filter(
            teacher= request.user.id,
            niveau=teacher.niveau,
            date=current_date,
            start_time__lte=current_time,
            end_time__gte=current_time,
        ).first()



        if not current_session:
            print("No active session found.")
            return Response({'error': 'No active session found.'}, status=status.HTTP_400_BAD_REQUEST)

        question_text = request.data.get('question_text', None)
        duration = request.data.get('duration', None)

        if not question_text:
            print("Question is required.")
            return Response({'error': 'Question is required.'}, status=status.HTTP_400_BAD_REQUEST)


        print('request.user',request.user)
        print('request.user.id',request.user.id)
        exercise_data = {
            'created_by': request.user.id,
            'question_text': question_text,
            'duration': duration,
            'session': current_session.id
        }
        print("Exercise data:", exercise_data)

        exercise_serializer = ExerciseSerializer(data=exercise_data)

        if exercise_serializer.is_valid():
            exercise = exercise_serializer.save()
            print("Exercise created successfully:", exercise)
            return Response(exercise_serializer.data, status=status.HTTP_201_CREATED)
        else:

            print("Serializer errors:", exercise_serializer.errors)
            return Response(exercise_serializer.errors, status=status.HTTP_400_BAD_REQUEST)



































    def get(self, request, *args, **kwargs):

        teacher = request.user.teacher_profile
        current_time = (timezone.now() + timedelta(hours=1)).time()
        current_date = timezone.now().date()


        print("Current time:", current_time)
        print("Current date:", current_date)
        print(teacher.niveau)

        current_session = Session.objects.filter(
          teacher=request.user.id,
          niveau=teacher.niveau,
          date=current_date,
          start_time__lte=current_time,
          end_time__gte=current_time,
        ).first()

        if not current_session:
          return Response({"detail": "No current session found."}, status=404)

        try:

            exercises = Exercise.objects.filter(session=current_session)
        except Exercise.DoesNotExist:

            return Response({"detail": "No exercises available."}, status=status.HTTP_404_NOT_FOUND)

        exercises_data = []

        for exercise in exercises:
          exercise_data = ExerciseSerializer(exercise).data

          student_answers = StudentInSessionExerciseAnswer.objects.filter(exercise=exercise)
          student_answers_data = StudentInSessionExerciseAnswerSerializer(student_answers, many=True).data
          exercise_data['student_answers'] = student_answers_data
          exercises_data.append(exercise_data)

        print('exercises_data',exercises_data)
        return Response(exercises_data, status=status.HTTP_200_OK)









class TeacherEvaluateExerciseAnswersView(APIView):
  permission_classes = [permissions.IsAuthenticated]

  def patch(self, request, *args, **kwargs):
    student_answer_id = kwargs.get('pk')


    print('patch')
    print(request.data)

    try:

      student_answer = StudentInSessionExerciseAnswer.objects.get(id=student_answer_id)
    except StudentInSessionExerciseAnswer.DoesNotExist:
      return Response({"detail": "Student answer not found."}, status=status.HTTP_404_NOT_FOUND)


    evaluation = request.data.get('evaluation')
    if evaluation:
      student_answer.evaluation = evaluation
      student_answer.save()


      serializer = StudentInSessionExerciseAnswerSerializer(student_answer)
      return Response(serializer.data, status=status.HTTP_200_OK)
    else:
      return Response({"detail": "Evaluation is required."}, status=status.HTTP_400_BAD_REQUEST)








class StudentEvaluationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):

        student = request.user


        try:


            latest_answer = StudentInSessionExerciseAnswer.objects.filter(student=student).order_by('created_at').last()
        except StudentInSessionExerciseAnswer.DoesNotExist:
            return Response({'error': 'No exercise answer found for the student.'}, status=status.HTTP_404_NOT_FOUND)


        serializer = StudentInSessionExerciseAnswerSerializer(latest_answer)
        print(serializer.data)

        return Response(serializer.data)









class StudentProfilesListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        students = User.objects.filter(studentprofile__isnull=False)
        serializer = UserSerializer(students, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
