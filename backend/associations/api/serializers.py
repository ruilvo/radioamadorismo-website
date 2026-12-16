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
        # Filter out id from validated_data to avoid IntegrityError
        id_val = validated_data.pop("id", None)
        
        if id_val:
            # to_internal_value already found existing by abrv and passed id
            return Association.objects.get(id=id_val)

        abrv = validated_data.get("abrv")
        
        if not abrv:
            raise serializers.ValidationError({"abrv": "This field is required"})
        
        obj, created = Association.objects.get_or_create(abrv=abrv, defaults=validated_data)
        
        # If we found an existing object, update its fields
        if not created:
            obj.name = validated_data.get("name", obj.name)
            obj.email = validated_data.get("email", obj.email)
            obj.website = validated_data.get("website", obj.website)
            obj.notes = validated_data.get("notes", obj.notes)
            obj.save()
        
        return obj

    def to_internal_value(self, data):
        """
        If abrv matches an existing record, return the full validated data
        with id attached so create() can update the existing record.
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
            # abrv doesn't exist yet - let it validate/create
            return super().to_internal_value(data)
        
        # No abrv provided - let parent handle it
        return super().to_internal_value(data)
