from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

#TODO how to replace
validate_hex_color = RegexValidator(
    regex=r"\A#[0-9A-Fa-f]{6}\Z",
    message="Enter a color in #RRGGBB format.",
)

validate_phone_number = RegexValidator(
    regex=r"\A\+?[0-9][0-9 ()-]{5,19}\Z",
    message="Enter a valid phone number.",
)


def validate_stl_size(file):
    if file.size > 25 * 1024 * 1024:
        raise ValidationError("The STL file must be 25 MB or smaller.")


def validate_image_size(file):
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("The image must be 5 MB or smaller.")