"""
Tests automatiques du backend :   python manage.py test

Ils vérifient les règles importantes : lecture publique, écriture réservée à l'admin,
détection des logos, envoi de plusieurs captures d'écran, certifications.
"""
import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from PIL import Image
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import Project, Skill
from .tech_catalog import detect

TEMP_MEDIA = tempfile.mkdtemp()


def png_file(name='capture.png', size=(60, 40)):
    buffer = io.BytesIO()
    Image.new('RGB', size, (20, 140, 200)).save(buffer, format='PNG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


class TechCatalogTests(SimpleTestCase):
    def test_nom_simple(self):
        found = detect('React js')
        self.assertTrue(found['found'])
        self.assertEqual(found['icon'], 'react:original')
        self.assertEqual(found['category'], 'frontend')

    def test_deux_logos_pour_html_css(self):
        self.assertEqual(detect('HTML/CSS')['icon'], 'html5:original,css3:original')

    def test_framework_prime_sur_langage(self):
        self.assertEqual(detect('Python / Django')['category'], 'backend')

    def test_nom_inconnu(self):
        found = detect('OutilTresRare')
        self.assertFalse(found['found'])
        self.assertEqual(found['category'], 'other')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ApiTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        cache.clear()  # remet à zéro les quotas anti-spam entre les tests
        self.api = APIClient()
        self.admin = get_user_model().objects.create_user('boss', password='mot-de-passe-123', is_staff=True)

    def login(self):
        response = self.api.post(
            '/api/auth/login/', {'username': 'boss', 'password': 'mot-de-passe-123'}, format='json'
        )
        self.assertEqual(response.status_code, 200)
        self.api.credentials(HTTP_AUTHORIZATION='Token ' + response.data['token'])

    def test_lecture_publique_ecriture_interdite(self):
        self.assertEqual(self.api.get('/api/skills/').status_code, 200)
        self.assertEqual(self.api.get('/api/projects/').status_code, 200)
        self.assertEqual(self.api.get('/api/certifications/').status_code, 200)
        self.assertEqual(self.api.post('/api/skills/', {'name': 'React'}, format='json').status_code, 401)

    def test_compte_non_admin_refuse(self):
        simple = get_user_model().objects.create_user('visiteur', password='x-mot-de-passe-1')
        token = Token.objects.create(user=simple)
        self.api.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        self.assertEqual(self.api.post('/api/skills/', {'name': 'React'}, format='json').status_code, 403)

    def test_ajout_competence_logo_automatique(self):
        self.login()
        response = self.api.post('/api/skills/', {'name': 'Docker', 'level': 55}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['icon'], 'docker:original')
        self.assertEqual(response.data['category'], 'devops')
        self.assertEqual(Skill.objects.count(), 1)

    def test_route_de_detection(self):
        data = self.api.get('/api/tech/detect/', {'name': 'Django REST Framework'}).data
        self.assertTrue(data['found'])
        self.assertEqual(data['category'], 'backend')

    def test_plusieurs_captures_et_reordonnancement(self):
        self.login()
        project = self.api.post(
            '/api/projects/',
            {'title': 'Demo', 'description_fr': 'Un projet', 'tags': ['React', 'React', ' Django ']},
            format='json',
        )
        self.assertEqual(project.status_code, 201)
        self.assertEqual(project.data['tags'], ['React', 'Django'])
        project_id = project.data['id']

        upload = self.api.post(
            f'/api/projects/{project_id}/images/',
            {'images': [png_file('a.png'), png_file('b.png')]},
            format='multipart',
        )
        self.assertEqual(upload.status_code, 201)
        images = upload.data['images']
        self.assertEqual(len(images), 2)
        self.assertTrue(images[0]['image'].endswith('.webp'))  # optimisée automatiquement

        reordered = self.api.post(
            f'/api/projects/{project_id}/images/reorder/',
            {'ids': [images[1]['id'], images[0]['id']]},
            format='json',
        )
        self.assertEqual(reordered.status_code, 200)
        self.assertEqual(reordered.data['images'][0]['id'], images[1]['id'])

        deleted = self.api.delete(f"/api/project-images/{images[0]['id']}/")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(Project.objects.get(pk=project_id).images.count(), 1)

    def test_certification_avec_image(self):
        self.login()
        response = self.api.post(
            '/api/certifications/',
            {'title': 'Flutter', 'issuer': 'Udemy', 'status': 'in_progress', 'date_obtained': '', 'image': png_file()},
            format='multipart',
        )
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data['date_obtained'])
        self.assertTrue(response.data['image'])

        cleared = self.api.patch(
            f"/api/certifications/{response.data['id']}/", {'clear_image': 'true'}, format='multipart'
        )
        self.assertEqual(cleared.status_code, 200)
        self.assertIsNone(cleared.data['image'])

    def test_contact_public(self):
        response = self.api.post(
            '/api/contact/', {'name': 'Ana', 'email': 'ana@example.com', 'message': 'Bonjour !'}, format='json'
        )
        self.assertEqual(response.status_code, 201)
