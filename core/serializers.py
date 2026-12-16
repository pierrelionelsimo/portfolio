from rest_framework import serializers

from .models import Certification, ContactMessage, Project, ProjectImage, Skill

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 Mo avant optimisation


def _check_image_size(value):
    if value and value.size > MAX_IMAGE_BYTES:
        raise serializers.ValidationError('Image trop lourde (10 Mo maximum).')
    return value


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ('id', 'name', 'level', 'category', 'icon')
        extra_kwargs = {
            'icon': {'required': False, 'allow_blank': True},
            'category': {'required': False, 'allow_blank': True},
        }

    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Le nom est obligatoire.')
        return value

    def update(self, instance, validated_data):
        # Nom modifié sans nouveau logo fourni → on re-détecte logo + catégorie depuis le nom.
        if 'name' in validated_data and validated_data['name'] != instance.name:
            validated_data.setdefault('icon', '')
            validated_data.setdefault('category', '')
        return super().update(instance, validated_data)


class ProjectImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectImage
        fields = ('id', 'image', 'caption', 'order')

    def validate_image(self, value):
        return _check_image_size(value)


class ProjectImageUpdateSerializer(ProjectImageSerializer):
    """Modification d'une capture existante : seulement la légende et l'ordre."""

    class Meta(ProjectImageSerializer.Meta):
        read_only_fields = ('image',)


class ProjectSerializer(serializers.ModelSerializer):
    images = ProjectImageSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = (
            'id', 'title', 'status', 'description_fr', 'description_en',
            'live_link', 'code_link', 'tags', 'images',
        )

    def validate_tags(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError('Une liste de technologies est attendue.')
        clean = []
        for tag in value:
            tag = str(tag).strip()
            if tag and tag not in clean:
                clean.append(tag)
        return clean[:20]


class CertificationSerializer(serializers.ModelSerializer):
    # Case « supprimer l'image actuelle » (le frontend l'envoie en multipart).
    clear_image = serializers.BooleanField(write_only=True, required=False, default=False)

    class Meta:
        model = Certification
        fields = (
            'id', 'title', 'issuer', 'status', 'date_obtained',
            'credential_id', 'credential_url', 'image', 'clear_image',
        )

    def validate_image(self, value):
        return _check_image_size(value)

    def create(self, validated_data):
        validated_data.pop('clear_image', None)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        clear = validated_data.pop('clear_image', False)
        new_image = validated_data.get('image')
        old_file = instance.image if instance.image else None
        if clear and not new_image:
            validated_data['image'] = None
        instance = super().update(instance, validated_data)
        if old_file and (clear or new_image):
            old_file.storage.delete(old_file.name)  # on libère l'ancien fichier
        return instance


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ('id', 'name', 'email', 'message', 'created_at')
        read_only_fields = ('created_at',)
