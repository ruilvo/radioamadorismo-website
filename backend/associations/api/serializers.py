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
        # First check if to_internal_value already resolved to an existing id
        if set(validated_data.keys()) == {"id"}:
            return Association.objects.get(id=validated_data["id"])

        # If id exists, return existing
        if "id" in validated_data:
            return Association.objects.get(id=validated_data["id"])

        abrv = validated_data.get("abrv")
        
        if not abrv:
            raise serializers.ValidationError({"abrv": "This field is required"})
        
        # Filter out id from defaults to avoid IntegrityError
        defaults = {k: v for k, v in validated_data.items() if k != "id"}
        obj, created = Association.objects.get_or_create(abrv=abrv, defaults=defaults)
        return obj

    def to_internal_value(self, data):
        """
        If abrv matches an existing record, return just {"id": existing.id}
        so create() can return the existing object without trying to create/update.
        Otherwise, create a new record.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        abrv = data.get("abrv")
        if abrv is not None:
            existing = Association.objects.filter(abrv=abrv).first()
            if existing:
                # Return only the id - the abrv and other fields will be ignored
                # since create() will just return the existing object
                return {"id": existing.id}
            # abrv doesn't exist yet - let it validate/create
            return super().to_internal_value(data)
        
        # No abrv provided - let parent handle it
        return super().to_internal_value(data)
