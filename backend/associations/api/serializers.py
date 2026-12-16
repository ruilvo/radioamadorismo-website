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
        # If to_internal_value found existing record, it returns {"id": X}
        # In that case, we just return the existing record
        if "id" in validated_data and len(validated_data) == 1:
            return Association.objects.get(id=validated_data["id"])
        
        # If id exists with other fields (unexpected), return existing by id
        if "id" in validated_data:
            return Association.objects.get(id=validated_data["id"])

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
        If abrv matches an existing record, return just {"id": existing.id}
        so drf_writable_nested and create() know to use the existing record.
        Otherwise, validate and create a new record.
        """
        if isinstance(data, dict) and "id" in data:
            return super().to_internal_value(data)
        
        abrv = data.get("abrv")
        if abrv is not None:
            existing = Association.objects.filter(abrv=abrv).first()
            if existing:
                # Return only the id - this tells drf_writable_nested to use existing
                print(f"DEBUG: to_internal_value found existing association for abrv={abrv}, id={existing.id}")
                return {"id": existing.id}
            print(f"DEBUG: to_internal_value did NOT find association for abrv={abrv}, falling through")
            # abrv doesn't exist yet - let it validate/create
            return super().to_internal_value(data)
        
        # No abrv provided - let parent handle it
        print(f"DEBUG: to_internal_value no abrv in data={data}, falling through")
        return super().to_internal_value(data)
