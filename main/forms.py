
from django import forms
from .models import User, Role,PermissionUserRole
from django.contrib.auth import authenticate


class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    # role = forms.ModelChoiceField(queryset=Role.objects.all(), required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        user.save()
        # if not user.role:
        #     user.role = Role.objects.get_or_create(name="viewer")[0]
        # if commit:
        #     user.save()
        return user

class LoginForm(forms.Form):
    email = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            user = authenticate(email=email, password=password)
            if not user:
                raise forms.ValidationError("Invalid email or password")
            if not user.is_active:
                raise forms.ValidationError("This account is inactive")
            cleaned_data['user'] = user

        return cleaned_data
    



class RoleForm(forms.ModelForm):
    class Meta:
        model = Role
        fields = ['name']




class PermissionForm(forms.Form):
    permissions = forms.MultipleChoiceField(
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    def __init__(self, *args, **kwargs):
        role = kwargs.pop('initial', {}).get('role')
        super(PermissionForm, self).__init__(*args, **kwargs)

        api_choices = [
                ('website|GET', 'GET /website/create/'),
                ('website|POST', 'POST /website/create/'),
                ('website|GET', 'GET /website/list/'),
                ('website|GET', 'GET /websites/<id>/'),
                ('website|PUT', 'PUT /websites/<id>/'),
                ('websites|DELETE', 'DELETE /websites/<id>/delete/'),
                ('website|DELETE', 'DELETE /websites/<id>/delete/'),
                ('website|GET', 'GET /preview/<id>/'),
            ]


        self.fields['permissions'].choices = api_choices

        if role:
            existing = PermissionUserRole.objects.filter(role=role)
            selected = [f"{p.resource}|{p.method}" for p in existing]
            self.initial['permissions'] = selected

        self.role = role

    def save(self):
        PermissionUserRole.objects.filter(role=self.role).delete()
        for permission in self.cleaned_data['permissions']:
            resource, method = permission.split('|')
            PermissionUserRole.objects.create(role=self.role, resource=resource, method=method)
