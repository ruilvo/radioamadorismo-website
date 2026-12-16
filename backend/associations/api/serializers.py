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
        # to_internal_value already resolved this to an existing object's id.
        if set(validated_data.keys()) == {"id"}:
            return Association.objects.get(id=validated_data["id"])

        abrv = validated_data.get("abrv")
        
        if not abrv:
            raise serializers.ValidationError({"abrv": "This field is required"})
        
        new_object, new_object_created = Association.objects.get_or_create(
            abrv=abrv,
            defaults=validated_data,
        )
        if not new_object_created:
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
        If abrv matches an existing record, return the full validated data with id
        attached, so extra fields (name, email, website, notes) can be updated.
        Otherwise, create a new record.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        abrv = data.get("abrv")
        if abrv is not None:
            existing = Association.objects.filter(abrv=abrv).first()
            if existing:
                validated = super().to_internal_value(data)
                validated["id"] = existing.id
                return validated
            # abrv exists but no existing record - let it validate/create
            # Return data unchanged so create() can use abrv
            return super().to_internal_value(data)
        
        # No abrv provided - let parent handle it
        return super().to_internal_value(data)
