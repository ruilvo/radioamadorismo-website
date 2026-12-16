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
        # Handle the case where abrv might not be in validated_data
        # due to how the parent serializer handles UniqueFieldsMixin
        abrv = validated_data.get("abrv")
        
        # If abrv is missing, we need to check if there's an id or raise error
        if not abrv:
            existing_id = validated_data.get("id")
            if existing_id:
                existing = Association.objects.filter(id=existing_id).first()
                if existing:
                    return existing
            # Re-raise to get a proper validation error
            raise serializers.ValidationError({"abrv": "This field is required"})
        
        new_object, new_object_created = Association.objects.get_or_create(
            abrv=abrv,
            defaults=validated_data,
        )
        if not new_object_created:
            # Only update writable fields if provided
            if "name" in validated_data:
                new_object.name = validated_data["name"]
            if "email" in validated_data:
                new_object.email = validated_data["email"]
            if "website" in validated_data:
                new_object.website = validated_data["website"]
            if "notes" in validated_data:
                new_object.notes = validated_data["notes"]
            new_object.save()
        return new_object

    def to_internal_value(self, data):
        """
        If abrv matches an existing record, replace data with {id: ...}
        to avoid creating duplicates. The existing record will be used instead.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        abrv = data.get("abrv")
        if abrv is not None:
            existing = Association.objects.filter(abrv=abrv).first()
            if existing:
                return {"id": existing.id}
            # abrv exists but no existing record - let it validate/create
            # Return data unchanged so create() can use abrv
            return super().to_internal_value(data)
        
        # No abrv provided - let parent handle it
        return super().to_internal_value(data)
