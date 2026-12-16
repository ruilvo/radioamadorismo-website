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

        # Filter out id from defaults if present (to avoid IntegrityError)
        defaults = {k: v for k, v in validated_data.items() if k != "id"}
        obj, created = Association.objects.get_or_create(abrv=abrv, defaults=defaults)

        # If we found an existing object, update its fields
        if not created:
            obj.name = validated_data.get("name", obj.name)
            obj.email = validated_data.get("email", obj.email)
            obj.website = validated_data.get("website", obj.website)
            obj.notes = validated_data.get("notes", obj.notes)
            obj.save()

        return obj
