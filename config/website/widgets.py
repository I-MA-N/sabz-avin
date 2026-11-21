from django import forms


class MduiTextFieldMixin:
    """Base widget that renders form fields with the <mdui-text-field> component.

    The field icon is removed from attrs and placed as an <mdui-icon> element
    inside slot="icon" so that filled icons are always used.
    """

    template_name = 'website/widgets/mdui_text_field.html'

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        context['widget']['mdui_icon'] = context['widget']['attrs'].pop('icon', None)
        return context


class MduiTextInput(MduiTextFieldMixin, forms.TextInput):
    pass


class MduiEmailInput(MduiTextFieldMixin, forms.EmailInput):
    pass


class MduiPasswordInput(MduiTextFieldMixin, forms.PasswordInput):
    pass


class MduiTextarea(MduiTextFieldMixin, forms.Textarea):
    def __init__(self, attrs=None):
        super().__init__(attrs)
        # mdui-text-field does not support cols
        self.attrs.pop('cols', None)
