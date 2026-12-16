from django.db.models import Max
from rest_framework import generics, mixins, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import Certification, ContactMessage, Project, ProjectImage, Skill
from .permissions import IsStaffOrReadOnly
from .serializers import (
    CertificationSerializer,
    ContactMessageSerializer,
    ProjectImageSerializer,
    ProjectImageUpdateSerializer,
    ProjectSerializer,
    SkillSerializer,
)
from .tech_catalog import detect

MAX_FILES_PER_UPLOAD = 20


# --------------------------------------------------------------------------- Authentification
class AdminLoginView(ObtainAuthToken):
    """
    POST {username, password} → {token, username}.
    Appelé par la fenêtre de connexion qui s'ouvre avec le « . » du pied de page.
    """

    # Pas d'authentification sur cette vue : un vieux token expiré envoyé par le navigateur
    # ne doit surtout pas empêcher de se reconnecter.
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        if not user.is_staff:
            return Response({'detail': 'Ce compte n\'a pas accès à l\'administration.'}, status=403)
        # Nouveau token à chaque connexion : la durée de vie repart de zéro.
        Token.objects.filter(user=user).delete()
        token = Token.objects.create(user=user)
        return Response({'token': token.key, 'username': user.get_username()})


class MeView(APIView):
    """Le frontend l'appelle au démarrage pour vérifier que le token enregistré est encore valide."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'username': request.user.get_username(), 'is_staff': request.user.is_staff})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.auth:
            request.auth.delete()  # le token est détruit côté serveur, pas seulement oublié par le navigateur
        return Response(status=status.HTTP_204_NO_CONTENT)


# --------------------------------------------------------------------------- Compétences
class SkillViewSet(viewsets.ModelViewSet):
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [IsStaffOrReadOnly]


class TechDetectView(APIView):
    """GET /api/tech/detect/?name=React → logo et catégorie détectés (aperçu dans le formulaire)."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(detect(request.query_params.get('name', '')[:100]))


# --------------------------------------------------------------------------- Projets
class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.prefetch_related('images')
    serializer_class = ProjectSerializer
    permission_classes = [IsStaffOrReadOnly]

    def _fresh(self, project):
        project = Project.objects.prefetch_related('images').get(pk=project.pk)
        return ProjectSerializer(project, context=self.get_serializer_context()).data

    @action(detail=True, methods=['post'], url_path='images', parser_classes=[MultiPartParser, FormParser])
    def add_images(self, request, pk=None):
        """POST multipart (champ « images », plusieurs fichiers) → ajoute des captures d'écran."""
        project = self.get_object()
        files = request.FILES.getlist('images') or request.FILES.getlist('image')
        if not files:
            return Response({'detail': 'Aucun fichier reçu.'}, status=400)
        if len(files) > MAX_FILES_PER_UPLOAD:
            return Response({'detail': f'{MAX_FILES_PER_UPLOAD} images maximum par envoi.'}, status=400)

        last = project.images.aggregate(m=Max('order'))['m']
        next_order = 0 if last is None else last + 1
        for offset, uploaded in enumerate(files):
            serializer = ProjectImageSerializer(
                data={'image': uploaded, 'caption': ''}, context=self.get_serializer_context()
            )
            serializer.is_valid(raise_exception=True)
            serializer.save(project=project, order=next_order + offset)
        return Response(self._fresh(project), status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='images/reorder')
    def reorder_images(self, request, pk=None):
        """POST {ids: [3, 1, 2]} → range les captures dans cet ordre (la première = couverture)."""
        project = self.get_object()
        try:
            ids = [int(i) for i in request.data.get('ids', [])]
        except (TypeError, ValueError):
            return Response({'detail': 'Liste d\'identifiants invalide.'}, status=400)
        images = {img.id: img for img in project.images.all()}
        if set(ids) != set(images) or len(ids) != len(images):
            return Response({'detail': 'La liste doit contenir toutes les captures du projet.'}, status=400)
        for position, image_id in enumerate(ids):
            images[image_id].order = position
        ProjectImage.objects.bulk_update(images.values(), ['order'])
        return Response(self._fresh(project))


class ProjectImageViewSet(mixins.UpdateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    """PATCH (légende) et DELETE d'une capture d'écran existante."""

    queryset = ProjectImage.objects.all()
    serializer_class = ProjectImageUpdateSerializer
    permission_classes = [IsStaffOrReadOnly]
    http_method_names = ['patch', 'delete', 'options']


# --------------------------------------------------------------------------- Certifications
class CertificationViewSet(viewsets.ModelViewSet):
    queryset = Certification.objects.all()
    serializer_class = CertificationSerializer
    permission_classes = [IsStaffOrReadOnly]


# --------------------------------------------------------------------------- Contact
class ContactMessageCreateView(generics.CreateAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'contact'  # 5 messages / heure / IP (voir settings.py)
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
