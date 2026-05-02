from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('signup/', UserCreate.as_view(), name='user_signup'),
    path('login/', LoginView.as_view(), name='user_signup'),
    path('logout/', LogoutView.as_view(), name='LogoutView'),
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    path('teacherpdfs/', TeacherPdfsView.as_view(), name='upload-pdfs'),
    path('studentspdfs/', StudentsPdfsView.as_view(), name='students_pdfs'),
    path('sessions/', AdministrationSessionView.as_view(), name='session-create'),
    path('teacher-sessions/', TeacherSessionView.as_view(), name='session-create'),
    path('teacher-sessions/<int:session_id>/', TeacherSessionView.as_view(), name='teacher-session-detail'),

    path('teachers/', TeacherListView.as_view(), name='teacher-list'),

    path('student-sessions/', StudentSessionView.as_view(), name='student-sessions'),



    path('student-current-session/', StudentCurrentSessionView.as_view(), name='student-current-session'),
    path('teacher-current-session/', TeacherCurrentSessionView.as_view(), name='teacher-current-session'),

    path('teacher-homework/', TeacherHomeworkView.as_view(), name='teacher-homework'),
    path('teacher-homework/<int:homework_id>/', TeacherHomeworkView.as_view()),

    path('student-homework/', StudentHomeworkView.as_view(), name='student_homework'),

    path('teacher-homework-list-with-answers/', TeacherHomeworkStudentAnswersView.as_view(),
       name='teacher_homework_with_answers'),

    path('in-session-exercise/', TeacherInSessionExerciseView.as_view(), name='in-session-exercise'),
    path('update-student-answer/<int:pk>/', TeacherEvaluateExerciseAnswersView.as_view(), name='update-student-answer'),

    path('student-in-session-exercises-list/', StudentInSessionExerciseListView.as_view(), name='student-in-session-exercises-list'),
    path('student-in-session-exercise-answer/', StudentInSessionExerciseAnswerView.as_view(), name='student-in-session-exercise-answer'),

    path('student-evaluation/', StudentEvaluationView.as_view(), name='student_evaluation'),

    path('student-profiles/', StudentProfilesListView.as_view(), name='student-profiles-list'),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
