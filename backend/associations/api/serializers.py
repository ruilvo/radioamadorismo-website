"""
Serializers for the associations API.
"""

from rest_framework import serializers

from drf_writable_nested.mixins import UniqueFieldsMixin

from associations.models import Association


class AssociationSerializer(UniqueFieldsMixin, serializers.ModelSerializer):
    __doc__ = Association.__doc__

    class Meta:
        model = Association
        fields = "__all__"
        validators = []

    def create(self, validated_data):
        """
        If this association exists, return it. Otherwise create it.
        """
        abrv = validated_data.get("abrv")
        if not abrv:
            raise serializers.ValidationError({"abrv": "This field is required"})

        # First check if the association exists by abrv
        existing = Association.objects.filter(abrv=abrv).first()
        if existing:
            # Update existing record
            for field in ["name", "email", "website", "notes"]:
                value = validated_data.get(field)
                if value is not None:
                    setattr(existing, field, value)
            existing.save()
            return existing

        # No existing record - create new one
        # Remove 'id' from the data to avoid IntegrityError if sequence is out of sync
        data_for_create = {k: v for k, v in validated_data.items() if k != "id"}
        return Association.objects.create(**data_for_create)
