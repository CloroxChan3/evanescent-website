# Media, Blog, and dashboard functions

Each entry links to its definition. The signature shows its inputs; helper calls are listed when they clarify where the work happens.

## [app/host/access.py](../../app/host/access.py)

Request guards for verified members and owners. Private routes use the guard again on each request.

- [`error`](../../app/host/access.py#L11) Inputs: `request, template, message, **context`. Calls `render`.
- [`protect`](../../app/host/access.py#L15). Builds the member or owner guard for a view. Inputs: `owner=False`.
- [`protect.outer`](../../app/host/access.py#L16) Inputs: `view`.
- [`protect.outer.guarded`](../../app/host/access.py#L18) Inputs: `request, *args, **kwargs`. Calls `Member.objects.filter`, `request.session.get`, `redirect`, `view`.

## [app/host/account_views.py](../../app/host/account_views.py)

Invite redemption, email confirmation, login, and logout. The login response adds the scoped status script without changing credential checks.

- [`verify_message`](../../app/host/account_views.py#L31) Inputs: `user`. Calls `signing.dumps`, `send_mail`.
- [`signup`](../../app/host/account_views.py#L44). Consumes a valid invitation and creates the account. Inputs: `request`. Calls `render`, `request.GET.get`, `request.POST.get`, `re.fullmatch`.
- [`resend`](../../app/host/account_views.py#L104) Inputs: `request`. Calls `request.POST.get`, `User.objects.filter`, `verify_message`, `LOG.warning`.
- [`verify_email`](../../app/host/account_views.py#L119). Confirms the member address after the verification form is submitted. Inputs: `request, token`. Calls `signing.loads`, `get_object_or_404`, `Member.objects.filter`, `timezone.now`.
- [`_render_login`](../../app/host/account_views.py#L137). Renders the native form and binds a fresh response nonce to its status script. Inputs: `request, message=None`. Calls `new_secret`, `render`, `error`.
- [`login_view`](../../app/host/account_views.py#L150). Checks credentials, email verification, and required MFA before setting the session. Inputs: `request`. Calls `_render_login`, `request.POST.get`, `re.fullmatch`, `Member.objects.filter`.
- [`logout_view`](../../app/host/account_views.py#L200). Ends the session through the existing POST route. Inputs: `request`. Calls `logout`, `redirect`.

## [app/host/appeal_api.py](../../app/host/appeal_api.py)

The bot's case registration and private appeal notification queue. Claim and acknowledgement are separate operations.

- [`configured`](../../app/host/appeal_api.py#L22) No declared inputs. Calls `discord_id`, `SECRET.fullmatch`.
- [`endpoint`](../../app/host/appeal_api.py#L38) Inputs: `request, action`. Calls `configured`, `request.headers.get`, `auth.isascii`, `compare_digest`.
- [`authorized_endpoint`](../../app/host/appeal_api.py#L48) Inputs: `request, action`. Calls `payload`, `error`, `register_case`, `claim`.
- [`register_case`](../../app/host/appeal_api.py#L62) Inputs: `data`. Calls `data.get`, `discord_id`, `parse_datetime`, `type`.
- [`claim`](../../app/host/appeal_api.py#L100) No declared inputs. Calls `timezone.now`, `DiscordAppealNotice.objects.filter`, `notices.filter`, `timedelta`.
- [`acknowledge`](../../app/host/appeal_api.py#L128) Inputs: `data`. Calls `data.get`, `type`, `SECRET.fullmatch`, `error`.

## [app/host/appeal_oauth.py](../../app/host/appeal_oauth.py)

Builds the Discord sign-in redirect and exchanges the callback for a Discord identity.

- [`NoRedirect.redirect_request`](../../app/host/appeal_oauth.py#L19) Inputs: `self, req, fp, code, msg, headers, newurl`.
- [`callback_url`](../../app/host/appeal_oauth.py#L23) No declared inputs. Calls `reverse`.
- [`authorize_url`](../../app/host/appeal_oauth.py#L27) Inputs: `state`. Calls `urlencode`, `callback_url`.
- [`fetch_json`](../../app/host/appeal_oauth.py#L43) Inputs: `request`. Calls `build_opener`, `response.read`, `ValueError`, `json.loads`.
- [`identify`](../../app/host/appeal_oauth.py#L54) Inputs: `code`. Calls `fetch_json`, `Request`, `urlencode`, `callback_url`.

## [app/host/appeal_public.py](../../app/host/appeal_public.py)

Accepts a ban appeal after Discord identity verification. Keeps applicant history scoped to that identity.

- [`clock`](../../app/host/appeal_public.py#L24) No declared inputs. Calls `timezone.now`.
- [`enabled`](../../app/host/appeal_public.py#L28) No declared inputs. Calls `appeal_api.configured`, `discord_id`.
- [`applicant`](../../app/host/appeal_public.py#L36) Inputs: `request`. Calls `request.session.get`, `clock`.
- [`show`](../../app/host/appeal_public.py#L47) Inputs: `request, message='', status=200`. Calls `applicant`, `DiscordAppeal.objects.none`, `DiscordBanCase.objects.none`, `DiscordAppeal.objects.filter`.
- [`start`](../../app/host/appeal_public.py#L72) Inputs: `request`. Calls `enabled`, `new_secret`, `request.session.pop`, `digest`.
- [`callback`](../../app/host/appeal_public.py#L86) Inputs: `request`. Calls `enabled`, `request.session.pop`, `request.GET.get`, `clock`.
- [`clear`](../../app/host/appeal_public.py#L114) Inputs: `request`. Calls `request.session.pop`, `redirect`.
- [`entry`](../../app/host/appeal_public.py#L122) Inputs: `request`. Calls `enabled`, `show`, `applicant`, `request.POST.get`.
- [`navigation`](../../app/host/appeal_public.py#L162) Inputs: `_request`. Calls `enabled`.

## [app/host/appeal_review.py](../../app/host/appeal_review.py)

Checks reviewer eligibility, records decisions, and queues only the final approved reversal.

- [`reviewer_links`](../../app/host/appeal_review.py#L22) No declared inputs. Calls `DiscordAccount.objects.filter`, `Q`, `F`.
- [`permitted`](../../app/host/appeal_review.py#L32) Inputs: `request`. Calls `enabled`, `request.session.get`, `hasattr`.
- [`inbox`](../../app/host/appeal_review.py#L44) Inputs: `request`. Calls `permitted`, `redirect`, `DiscordAppeal.objects.filter`, `render`.
- [`decision_context`](../../app/host/appeal_review.py#L58) Inputs: `appeal, identity`. Calls `reviewer_links`, `alternatives.exists`.
- [`review_page`](../../app/host/appeal_review.py#L64) Inputs: `request, appeal, message='', status=200`. Calls `reviewer_links`, `decision_context`, `render`, `appeal.reviews.order_by`.
- [`detail`](../../app/host/appeal_review.py#L87) Inputs: `request, reference`. Calls `permitted`, `redirect`, `transaction.atomic`, `get_object_or_404`.
- [`verify_manual`](../../app/host/appeal_review.py#L110). Records an owner's check of a ban that has no linked case. Inputs: `request, appeal`. Calls `review_page`, `request.POST.get`, `discord_id`, `timezone.now`.
- [`record_review`](../../app/host/appeal_review.py#L128). Records the decision and queues a reversal only when approval is final. Inputs: `request, appeal, identity`. Calls `review_page`, `request.POST.get`, `decision_context`, `appeal.reviews.order_by`.

## [app/host/blog_routing.py](../../app/host/blog_routing.py)

Selects the public Blog routes by host. The private editor remains on Media.

- [`BlogHostMiddleware.__init__`](../../app/host/blog_routing.py#L7) Inputs: `self, get_response`.
- [`BlogHostMiddleware.__call__`](../../app/host/blog_routing.py#L10) Inputs: `self, request`. Calls `request.get_host`, `self.get_response`.

## [app/host/blog_views.py](../../app/host/blog_views.py)

Public posts and search, sitemap, owner editor, slug assignment, and announcement changes tied to publication.

- [`published_posts`](../../app/host/blog_views.py#L20). Filters the list to published posts with a publish time no later than now. No declared inputs. Calls `BlogPost.objects.filter`, `timezone.now`.
- [`public_response`](../../app/host/blog_views.py#L26) Inputs: `request, template, context`. Calls `render`, `context.get`.
- [`index`](../../app/host/blog_views.py#L41) Inputs: `request`. Calls `request.GET.get`, `published_posts`, `posts.exists`, `posts.exclude`.
- [`robots`](../../app/host/blog_views.py#L73) Inputs: `request`. Calls `HttpResponse`.
- [`sitemap`](../../app/host/blog_views.py#L81) Inputs: `request`. Calls `render`, `published_posts`.
- [`article`](../../app/host/blog_views.py#L94) Inputs: `request, slug`. Calls `get_object_or_404`, `published_posts`, `max`, `post.body.split`.
- [`dashboard`](../../app/host/blog_views.py#L102) Inputs: `request`. Calls `BlogPost.objects.order_by`, `Paginator`, `request.GET.get`, `render`.
- [`available_slug`](../../app/host/blog_views.py#L108). Reserves space for a numeric suffix when another post uses the same slug. Inputs: `title`. Calls `slugify`, `BlogPost.objects.filter`.
- [`edit`](../../app/host/blog_views.py#L122) Inputs: `request, pk=None`. Calls `get_object_or_404`, `BlogPostForm`, `request.POST.get`, `HttpResponseBadRequest`.

## [app/host/bot_configuration.py](../../app/host/bot_configuration.py)

Defaults and validation for the values stored in the Discord dashboard.

- [`defaults`](../../app/host/bot_configuration.py#L31) No declared inputs. Calls `dict.fromkeys`.
- [`validate`](../../app/host/bot_configuration.py#L37) Inputs: `data`. Calls `defaults`, `ValueError`, `any`, `type`.

## [app/host/bot_dashboard.py](../../app/host/bot_dashboard.py)

Renders or saves owner configuration and serves it to the bot. A config request timestamp is not an application receipt.

- [`available`](../../app/host/bot_dashboard.py#L34) No declared inputs. Calls `configured`, `SECRET.fullmatch`.
- [`get_config`](../../app/host/bot_dashboard.py#L41) No declared inputs. Calls `DiscordBotConfiguration.objects.get_or_create`, `defaults`.
- [`display`](../../app/host/bot_dashboard.py#L47) Inputs: `request, row, data, error=None, saved=False`. Calls `render`, `MODULES.items`, `RSS_FEEDS.items`, `timezone.now`.
- [`dashboard`](../../app/host/bot_dashboard.py#L61) Inputs: `request`. Calls `available`, `render`, `get_config`, `display`.
- [`config_api`](../../app/host/bot_dashboard.py#L89). Returns this server's configuration and records the time it was requested. Inputs: `request`. Calls `available`, `request.headers.get`, `authorization.isascii`, `compare_digest`.

## [app/host/device_views.py](../../app/host/device_views.py)

Creates a new ShareX config or revokes a device upload key.

- [`issue_key`](../../app/host/device_views.py#L20) Inputs: `request`. Calls `request.POST.get`, `new_secret`, `transaction.atomic`, `UploadKey.objects.filter`.
- [`revoke_key`](../../app/host/device_views.py#L47) Inputs: `request, pk`. Calls `UploadKey.objects.filter`, `timezone.now`, `redirect`, `protect`.

## [app/host/discord_bridge.py](../../app/host/discord_bridge.py)

Media account linking, own-storage requests, blog destinations, and publication notices. Each service endpoint checks its configured audience.

- [`discord_id`](../../app/host/discord_bridge.py#L39) Inputs: `value`. Calls `SNOWFLAKE.fullmatch`.
- [`configured`](../../app/host/discord_bridge.py#L43) No declared inputs. Calls `discord_id`, `SECRET.fullmatch`.
- [`error`](../../app/host/discord_bridge.py#L54) Inputs: `message, status=400`. Calls `JsonResponse`.
- [`audit`](../../app/host/discord_bridge.py#L58) Inputs: `member, event, subject`. Calls `Audit.objects.create`.
- [`set_destination`](../../app/host/discord_bridge.py#L62) Inputs: `member, channel`. Calls `DiscordDestination.objects.update_or_create`, `DiscordDestination.objects.filter`, `DiscordAnnouncement.objects.filter`, `audit`.
- [`render_settings`](../../app/host/discord_bridge.py#L76) Inputs: `request, *, code=None, notice=None, status=200, submitted_channel=None`. Calls `DiscordAccount.objects.filter`, `DiscordDestination.objects.filter`, `DiscordAnnouncement.objects.filter`, `render`.
- [`issue_link_code`](../../app/host/discord_bridge.py#L102). Creates a short-lived code for linking the signed-in Media account. Inputs: `member`. Calls `DiscordAccount.objects.filter`, `claim_cooldown`, `new_secret`, `DiscordLinkCode.objects.update_or_create`.
- [`web_settings`](../../app/host/discord_bridge.py#L122) Inputs: `request`. Calls `configured`, `render_settings`, `request.POST.get`, `issue_link_code`.
- [`api_key`](../../app/host/discord_bridge.py#L154) Inputs: `scope`.
- [`api_key.wrap`](../../app/host/discord_bridge.py#L155) Inputs: `view`. Calls `csrf_exempt`.
- [`api_key.wrap.guarded`](../../app/host/discord_bridge.py#L158) Inputs: `request, *args, **kwargs`. Calls `configured`, `request.headers.get`, `auth.isascii`, `compare_digest`.
- [`payload`](../../app/host/discord_bridge.py#L175) Inputs: `request`. Calls `json.loads`, `value.get`.
- [`linked_member`](../../app/host/discord_bridge.py#L188) Inputs: `identity`. Calls `discord_id`, `DiscordAccount.objects.select_related`, `F`.
- [`usage`](../../app/host/discord_bridge.py#L204) Inputs: `member`. Calls `account_used`, `account_cap`, `max`.
- [`member_api`](../../app/host/discord_bridge.py#L211) Inputs: `request, action`. Calls `payload`, `discord_id`, `data.get`, `error`.
- [`redeem_link`](../../app/host/discord_bridge.py#L271). Consumes the link code and binds the Discord identity. Inputs: `identity, code`. Calls `SECRET.fullmatch`, `error`, `DiscordLinkCode.objects.select_related`, `digest`.
- [`queue_announcement`](../../app/host/discord_bridge.py#L298). Queue one notice per post, only for a channel set at publication. Inputs: `post`. Calls `configured`, `timezone.now`, `DiscordDestination.objects.filter`, `DiscordAnnouncement.objects.get_or_create`.
- [`cancel_announcement`](../../app/host/discord_bridge.py#L310). Cancels a pending notice when the post is no longer public. Inputs: `post`. Calls `DiscordAnnouncement.objects.filter`.
- [`publisher_api`](../../app/host/discord_bridge.py#L318) Inputs: `request, action`. Calls `payload`, `error`, `claim_announcement`, `authorize_announcement`.
- [`claim_announcement`](../../app/host/discord_bridge.py#L332). Leases one eligible announcement for the bot. No declared inputs. Calls `timezone.now`, `DiscordAnnouncement.objects.filter`, `timedelta`, `DiscordDestination.objects.filter`.
- [`receipt_rows`](../../app/host/discord_bridge.py#L373) Inputs: `data`. Calls `data.get`, `type`, `SECRET.fullmatch`, `DiscordAnnouncement.objects.filter`.
- [`authorize_announcement`](../../app/host/discord_bridge.py#L390). Rechecks that a claimed announcement is still eligible to send. Inputs: `data`. Calls `receipt_rows`, `error`, `timezone.now`, `DiscordDestination.objects.filter`.
- [`finish_announcement`](../../app/host/discord_bridge.py#L424). Records the outcome of the announcement. Inputs: `data`. Calls `receipt_rows`, `data.get`, `error`, `discord_id`.

## [app/host/discord_owner.py](../../app/host/discord_owner.py)

Checks the current linked owner and handles confirmation for Media actions started in Discord.

- [`still_linked_owner`](../../app/host/discord_owner.py#L22). Rechecks that the Discord identity owns the same active Media account. Inputs: `owner, discord_user`. Calls `Member.objects.filter`.
- [`request_approval`](../../app/host/discord_owner.py#L37). Starts a confirmation for an allowed Discord owner action. Inputs: `owner, discord_user, data`. Calls `data.get`, `invite_email`, `type`, `OwnerActionError`.
- [`confirm_approval`](../../app/host/discord_owner.py#L101). Checks the current owner and confirmation before applying the existing action. Inputs: `owner, discord_user, raw_code`. Calls `re.fullmatch`, `OwnerActionError`, `transaction.atomic`, `still_linked_owner`.

## [app/host/management/commands/bootstrap_owner.py](../../app/host/management/commands/bootstrap_owner.py)

- [`Command.add_arguments`](../../app/host/management/commands/bootstrap_owner.py#L25) Inputs: `self, parser`. Calls `parser.add_argument`.
- [`Command.handle`](../../app/host/management/commands/bootstrap_owner.py#L28) Inputs: `self, *args, **options`. Calls `get_user_model`, `validate_email`, `user_model.objects.filter`, `CommandError`.

## [app/host/management/commands/enroll_appeal_reviewer.py](../../app/host/management/commands/enroll_appeal_reviewer.py)

- [`Command.add_arguments`](../../app/host/management/commands/enroll_appeal_reviewer.py#L17) Inputs: `self, parser`. Calls `parser.add_argument`.
- [`Command.handle`](../../app/host/management/commands/enroll_appeal_reviewer.py#L21) Inputs: `self, handle, remove, **options`. Calls `Member.objects.filter`, `CommandError`, `DiscordAppealReviewer.objects.filter`, `self.stdout.write`.

## [app/host/management/commands/purge_deleted_members.py](../../app/host/management/commands/purge_deleted_members.py)

- [`expired_members`](../../app/host/management/commands/purge_deleted_members.py#L15) Inputs: `now`. Calls `Member.objects.filter`.
- [`purge_member`](../../app/host/management/commands/purge_deleted_members.py#L20) Inputs: `pk, now`. Calls `expired_members`, `Media.objects.filter`, `media.values_list`, `any`.
- [`remove_queued_blobs`](../../app/host/management/commands/purge_deleted_members.py#L43) No declared inputs. Calls `VaultRemoval.objects.order_by`, `VAULT_NAME.fullmatch`, `OSError`, `blob.delete`.
- [`Command.add_arguments`](../../app/host/management/commands/purge_deleted_members.py#L61) Inputs: `self, parser`. Calls `parser.add_argument`.
- [`Command.handle`](../../app/host/management/commands/purge_deleted_members.py#L66) Inputs: `self, *args, **options`. Calls `timezone.now`, `expired_members`, `self.stdout.write`, `sum`.

## [app/host/media_views.py](../../app/host/media_views.py)

The member gallery, private downloads, and explicit sharing or removal. Public previews only resolve when a current share link exists.

- [`gallery`](../../app/host/media_views.py#L19). Renders the member's private library with its storage summary. Inputs: `request`. Calls `Media.objects.filter`, `UploadKey.objects.filter`, `render`, `account_used`.
- [`owned`](../../app/host/media_views.py#L37). Looks up a file within the signed-in member's library. Inputs: `request, private_id`. Calls `get_object_or_404`.
- [`image_file`](../../app/host/media_views.py#L41) Inputs: `media`. Calls `FileResponse`.
- [`private_item`](../../app/host/media_views.py#L54) Inputs: `request, private_id`. Calls `render`, `owned`, `protect`.
- [`private_file`](../../app/host/media_views.py#L64) Inputs: `request, private_id`. Calls `image_file`, `owned`, `protect`.
- [`share`](../../app/host/media_views.py#L70). Creates a public link for an existing private image. Inputs: `request, private_id`. Calls `transaction.atomic`, `owned`, `new_secret`, `media.save`.
- [`unshare`](../../app/host/media_views.py#L81). Revokes the current public link without removing the private copy. Inputs: `request, private_id`. Calls `Media.objects.filter`, `owned`, `redirect`, `protect`.
- [`remove`](../../app/host/media_views.py#L88) Inputs: `request, private_id`. Calls `request.POST.get`, `HttpResponse`, `transaction.atomic`, `owned`.
- [`remove.lambda at line 94`](../../app/host/media_views.py#L94) No declared inputs.
- [`shared_preview`](../../app/host/media_views.py#L99). Renders the public preview for a current shared image. Inputs: `request, share_id`. Calls `get_object_or_404`, `render`, `preferences`.
- [`shared_file`](../../app/host/media_views.py#L116). Serves the image bytes for a current share link. Inputs: `request, share_id`. Calls `image_file`, `get_object_or_404`.

## [app/host/migrations/0003_member_capacity_handle.py](../../app/host/migrations/0003_member_capacity_handle.py)

- [`set_caps`](../../app/host/migrations/0003_member_capacity_handle.py#L3) Inputs: `apps, schema_editor`. Calls `apps.get_model`, `Member.objects.filter`.

## [app/host/owner_accounts.py](../../app/host/owner_accounts.py)

Creates email-bound invitations and changes account access while preserving retention rules.

- [`OwnerActionError.__init__`](../../app/host/owner_accounts.py#L19) Inputs: `self, message, status=400`.
- [`invite_email`](../../app/host/owner_accounts.py#L24) Inputs: `value`. Calls `value.strip`, `ValidationError`, `validate_email`, `OwnerActionError`.
- [`make_invite`](../../app/host/owner_accounts.py#L36). Creates an invitation for a specific email within the member limit. Inputs: `actor, email`. Calls `invite_email`, `User.objects.filter`, `OwnerActionError`, `member_count`.
- [`change_access`](../../app/host/owner_accounts.py#L53) Inputs: `actor, member_id, action, *, source='website'`. Calls `Member.objects.select_related`, `OwnerActionError`, `timezone.now`, `UploadKey.objects.filter`.

## [app/host/owner_views.py](../../app/host/owner_views.py)

Storage overview, member management, inventory, and auditable inspection or removal of private files.

- [`audit`](../../app/host/owner_views.py#L26) Inputs: `request, event, subject, reason=''`. Calls `Audit.objects.create`.
- [`owner`](../../app/host/owner_views.py#L32) Inputs: `request`. Calls `Member.objects.select_related`, `totals`, `render`, `Invite.objects.order_by`.
- [`create_invite`](../../app/host/owner_views.py#L62) Inputs: `request`. Calls `request.POST.get`, `make_invite`, `HttpResponse`, `render`.
- [`revoke_invite`](../../app/host/owner_views.py#L77) Inputs: `request, pk`. Calls `transaction.atomic`, `Invite.objects.filter`, `timezone.now`, `audit`.
- [`manage_member`](../../app/host/owner_views.py#L89) Inputs: `request, pk`. Calls `get_object_or_404`, `Member.objects.select_related`, `request.POST.get`, `transaction.atomic`.
- [`member_inventory`](../../app/host/owner_views.py#L117) Inputs: `request, pk`. Calls `get_object_or_404`, `Member.objects.select_related`, `Media.objects.filter`, `render`.
- [`inspect_file`](../../app/host/owner_views.py#L125). Checks the owner and reason, records the inspection, then serves the file. Inputs: `request, pk`. Calls `get_object_or_404`, `request.POST.get`, `HttpResponse`, `audit`.
- [`admin_remove`](../../app/host/owner_views.py#L136). Requires a reason and confirmation before removing an image. Inputs: `request, pk`. Calls `request.POST.get`, `HttpResponse`, `transaction.atomic`, `get_object_or_404`.
- [`admin_remove.lambda at line 145`](../../app/host/owner_views.py#L145) No declared inputs.

## [app/host/preference_views.py](../../app/host/preference_views.py)

Embed settings, verified address changes, and password-reset cooldown.

- [`EmbedForm.clean_color`](../../app/host/preference_views.py#L52) Inputs: `self`.
- [`EmailChangeForm.clean_email`](../../app/host/preference_views.py#L69) Inputs: `self`.
- [`preferences`](../../app/host/preference_views.py#L73) Inputs: `member`. Calls `EmbedPreference.objects.filter`, `EmbedPreference`.
- [`settings_page`](../../app/host/preference_views.py#L77) Inputs: `request, *, embed_form=None, email_form=None, error=None, notice=None, status=200`. Calls `PendingEmailChange.objects.filter`, `timezone.now`, `render`, `EmbedForm`.
- [`account_settings`](../../app/host/preference_views.py#L101) Inputs: `request`. Calls `settings_page`, `request.POST.get`, `EmbedForm`, `preferences`.
- [`address_available`](../../app/host/preference_views.py#L123) Inputs: `email, user`. Calls `User.objects.exclude`.
- [`credential_digest`](../../app/host/preference_views.py#L130) Inputs: `user`. Calls `digest`, `user.get_session_auth_hash`.
- [`request_email_change`](../../app/host/preference_views.py#L134). Starts verification for the proposed new address. Inputs: `request`. Calls `EmailChangeForm`, `form.is_valid`, `settings_page`, `user.check_password`.
- [`confirm_email_change`](../../app/host/preference_views.py#L196). Applies the verified address and invalidates existing web sessions. Inputs: `request, token`. Calls `re.fullmatch`, `digest`, `pending_change`, `render`.
- [`confirm_email_change.pending_change`](../../app/host/preference_views.py#L201) No declared inputs. Calls `PendingEmailChange.objects.filter`, `timezone.now`, `secrets.compare_digest`, `credential_digest`.
- [`CooldownResetForm.get_users`](../../app/host/preference_views.py#L255) Inputs: `self, email`. Calls `Member.objects.filter`.
- [`CooldownResetView.form_valid`](../../app/host/preference_views.py#L264) Inputs: `self, form`. Calls `unicodedata.normalize`, `claim_cooldown`, `redirect`.

## [app/host/quota.py](../../app/host/quota.py)

Calculates storage use, pending deletion use, member slots, and account caps.

- [`totals`](../../app/host/quota.py#L10) Inputs: `member=None`. Calls `Media.objects.filter`, `live.filter`, `live.aggregate`, `Sum`.
- [`legacy_total`](../../app/host/quota.py#L17) No declared inputs. Calls `StoragePolicy.objects.values_list`.
- [`pending_purge_bytes`](../../app/host/quota.py#L21) No declared inputs. Calls `VaultRemoval.objects.aggregate`, `Sum`.
- [`pool_total`](../../app/host/quota.py#L25) Inputs: `staff=False`. Calls `Media.objects.filter`, `Sum`, `pending_purge_bytes`.
- [`shared_total`](../../app/host/quota.py#L35) No declared inputs. Calls `totals`, `legacy_total`, `pending_purge_bytes`.
- [`member_count`](../../app/host/quota.py#L39) No declared inputs. Calls `Member.objects.filter`.
- [`pending_invites`](../../app/host/quota.py#L43) No declared inputs. Calls `Invite.objects.filter`, `timezone.now`.
- [`account_used`](../../app/host/quota.py#L47) Inputs: `member`. Calls `totals`, `legacy_total`.
- [`account_cap`](../../app/host/quota.py#L52) Inputs: `member`. Calls `min`.

## [app/host/security.py](../../app/host/security.py)

Application response policy, token digests, and rate controls.

- [`new_secret`](../../app/host/security.py#L25) No declared inputs. Calls `secrets.token_urlsafe`.
- [`digest`](../../app/host/security.py#L29) Inputs: `kind, value`. Calls `hmac.new`, `settings.TOKEN_KEY.encode`.
- [`limit`](../../app/host/security.py#L35) Inputs: `kind, count, window`.
- [`limit.outer`](../../app/host/security.py#L36) Inputs: `view`.
- [`limit.outer.guard`](../../app/host/security.py#L38) Inputs: `request, *args, **kwargs`. Calls `request.headers.get`, `request.META.get`, `time.time`, `digest`.
- [`HeadersMiddleware.__init__`](../../app/host/security.py#L65) Inputs: `self, get_response`.
- [`HeadersMiddleware.__call__`](../../app/host/security.py#L68) Inputs: `self, request`. Calls `self.get_response`, `response.setdefault`.
- [`claim_cooldown`](../../app/host/security.py#L81). Reserve a rolling interval, using a keyed digest instead of raw email. Inputs: `kind, value, seconds`. Calls `time.time`, `digest`, `transaction.atomic`, `RateBucket.objects.get_or_create`.

## [app/host/templatetags/shadcn.py](../../app/host/templatetags/shadcn.py)

- [`component_attrs`](../../app/host/templatetags/shadcn.py#L16) Inputs: `name, extra_class=''`. Calls `unescape`.
- [`ui_attrs`](../../app/host/templatetags/shadcn.py#L24) Inputs: `name, extra_class=''`. Calls `format_html_join`, `component_attrs`.
- [`ui_field`](../../app/host/templatetags/shadcn.py#L29) Inputs: `field`. Calls `field.as_widget`, `component_attrs`.
- [`ui_label`](../../app/host/templatetags/shadcn.py#L34) Inputs: `field`. Calls `field.label_tag`, `component_attrs`.

## [app/host/templatetags/storage_units.py](../../app/host/templatetags/storage_units.py)

- [`decimal_size`](../../app/host/templatetags/storage_units.py#L7) Inputs: `value`.

## [app/host/upload_views.py](../../app/host/upload_views.py)

Checks the upload key and limits, sanitizes the image, then writes metadata and the private file.

- [`sanitized`](../../app/host/upload_views.py#L26). Decodes and re-encodes an accepted image rather than storing original bytes. Inputs: `upload`. Calls `UploadRejected`, `warnings.catch_warnings`, `warnings.simplefilter`, `Image.open`.
- [`upload_api`](../../app/host/upload_views.py#L53). Validates the key, image, and quota before accepting the upload. Inputs: `request`. Calls `request.headers.get`, `re.fullmatch`, `JsonResponse`, `digest`.
- [`upload_api.active_key`](../../app/host/upload_views.py#L59) No declared inputs. Calls `UploadKey.objects.select_related`.

## [app/moderation/api.py](../../app/moderation/api.py)

Validates bot case records and accepts updates by revision for the configured server.

- [`available`](../../app/moderation/api.py#L26) No declared inputs. Calls `discord_id`, `SECRET.fullmatch`.
- [`positive_integer`](../../app/moderation/api.py#L38) Inputs: `value`. Calls `type`.
- [`revision_number`](../../app/moderation/api.py#L42) Inputs: `value`. Calls `type`.
- [`error`](../../app/moderation/api.py#L46) Inputs: `message, status=400`. Calls `JsonResponse`.
- [`parse_record`](../../app/moderation/api.py#L50) Inputs: `data`. Calls `parse_datetime`, `positive_integer`, `revision_number`, `discord_id`.
- [`record`](../../app/moderation/api.py#L83) Inputs: `data`. Calls `parse_record`, `error`, `value.pop`, `ModerationCase.objects.select_for_update`.
- [`moderation_api`](../../app/moderation/api.py#L111) Inputs: `request, action`. Calls `available`, `request.headers.get`, `authorization.isascii`, `compare_digest`.

## [app/moderation/queue.py](../../app/moderation/queue.py)

Validates reversal requests, leases queued unbans, and records outcomes. Expired claims need review instead of automatic replay.

- [`applicable`](../../app/moderation/queue.py#L19) Inputs: `case`. Calls `ModerationCase.objects.filter`.
- [`enqueue_unban`](../../app/moderation/queue.py#L34) Inputs: `*, case, actor, source`. Calls `ValueError`, `ModerationCase.objects.select_for_update`, `applicable`, `_write_unban`.
- [`enqueue_approved_appeal`](../../app/moderation/queue.py#L44). Queues a reversal for a finalized approval without replacing the original case. Inputs: `*, review`. Calls `DiscordAppealReview.objects.select_related`, `ValueError`, `ModerationCase.objects.select_for_update`, `applicable`.
- [`_write_unban`](../../app/moderation/queue.py#L68) Inputs: `case, actor, source`. Calls `UnbanJob.objects.get_or_create`, `Audit.objects.create`.
- [`expire_claims`](../../app/moderation/queue.py#L82). Marks expired claims for manual verification. Inputs: `guild_id, now`. Calls `UnbanJob.objects.filter`.
- [`claim_unban`](../../app/moderation/queue.py#L91). Leases an eligible queued unban job to the bot. Inputs: `guild_id`. Calls `timezone.now`, `expire_claims`, `UnbanJob.objects.filter`, `applicable`.
- [`ack_unban`](../../app/moderation/queue.py#L120). Collects the outcome for the exact leased unban job. Inputs: `*, guild_id, job_id, receipt, outcome`. Calls `timezone.now`, `expire_claims`, `UnbanJob.objects.select_for_update`, `compare_digest`.

## [app/moderation/views.py](../../app/moderation/views.py)

Owner-only case search and a confirmed unban request.

- [`dashboard`](../../app/moderation/views.py#L20) Inputs: `request`. Calls `ModerationCase.objects.filter`, `OuterRef`, `Exists`, `request.POST.get`.
- [`request_unban`](../../app/moderation/views.py#L60). Requires a confirmed owner POST before queuing a reversal. Inputs: `request, number`. Calls `available`, `get_object_or_404`, `request.POST.get`, `render`.

## [app/templates/login.html](../../app/templates/login.html)

Browser feedback only. The native form still submits if the optional script is blocked.

- [`immediately invoked function`](../../app/templates/login.html#L59) No declared inputs.
- [`immediately invoked function.announce`](../../app/templates/login.html#L68) Inputs: `message`. Entry point: `const restingLabel = label.textContent;`.
- [`immediately invoked function.form.addEventListener callback`](../../app/templates/login.html#L73) Inputs: `event`. Entry point: `label.textContent = message;`.
- [`immediately invoked function.form.addEventListener callback.window.setTimeout callback`](../../app/templates/login.html#L84) No declared inputs. Entry point: `button.dataset.pending = '';`.
- [`immediately invoked function.form.addEventListener callback.window.setTimeout callback`](../../app/templates/login.html#L85) No declared inputs. Entry point: `announce('Signing in…');`.
- [`immediately invoked function.window.addEventListener callback`](../../app/templates/login.html#L90) No declared inputs. Entry point: `];`.
- [`immediately invoked function.window.addEventListener callback.timers.forEach callback`](../../app/templates/login.html#L91) Inputs: `timer`. Entry point: `});`.

## Dashboard component adapter

- [`component_attrs`](../../app/host/templatetags/midone.py): returns the Midone attribute mapping for controls, or delegates card attributes to shadcn.
- [`ui_attrs`](../../app/host/templatetags/midone.py): safely formats the registry attributes into template markup.
- [`ui_field`](../../app/host/templatetags/midone.py): renders the existing Django widget using Midone input or textarea styles.
- [`ui_label`](../../app/host/templatetags/midone.py): renders the original accessible field label with registry styling.
