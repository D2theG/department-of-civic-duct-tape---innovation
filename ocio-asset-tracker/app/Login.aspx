<%@ Page Language="C#" MasterPageFile="~/Site.master" AutoEventWireup="true" CodeFile="Login.aspx.cs" Inherits="LoginPage" %>
<asp:Content ContentPlaceHolderID="Main" runat="server">
  <section class="card narrow">
    <h1>Sign in</h1>
    <p class="muted">Use your Asset Tracker account. (Single sign-on is "on the roadmap".)</p>
    <asp:Label runat="server" ID="error" CssClass="error" Visible="false" />
    <label>Username <asp:TextBox runat="server" ID="username" autocomplete="username" /></label>
    <label>Password <asp:TextBox runat="server" ID="password" TextMode="Password" autocomplete="current-password" /></label>
    <asp:Button runat="server" ID="signIn" Text="Sign in" OnClick="SignIn_Click" CssClass="btn" />
  </section>
</asp:Content>
