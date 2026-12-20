# Tests and staging functions

Each entry links to its definition. The signature shows its inputs; helper calls are listed when they clarify where the work happens.

## [app/host/test_appeals.py](../../app/host/test_appeals.py)

- [`AppealTests.api`](../../app/host/test_appeals.py#L37) Inputs: `self, action, key=KEY, host='testserver', **data`. Calls `self.client.post`.
- [`AppealTests.case`](../../app/host/test_appeals.py#L46) Inputs: `self, subject=SUBJECT, issuer=OWNER, number=1`. Calls `timezone.now`, `ModerationCase.objects.create`, `DiscordBanCase.objects.create`.
- [`AppealTests.applicant`](../../app/host/test_appeals.py#L61) Inputs: `self, subject=SUBJECT, csrf=False`. Calls `Client`, `anon.get`, `parse_qs`, `urlsplit`.
- [`AppealTests.submit`](../../app/host/test_appeals.py#L74) Inputs: `self, anon=None, case=None`. Calls `self.applicant`, `anon.post`.
- [`AppealTests.reviewer`](../../app/host/test_appeals.py#L81) Inputs: `self, identity, *, staff=False, eligible=True, mfa=True`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`, `DiscordAccount.objects.create`.
- [`AppealTests.review`](../../app/host/test_appeals.py#L104) Inputs: `self, client, path, decision='accepted', note=''`. Calls `client.post`.
- [`AppealTests.test_disabled_by_default_and_blog_host_isolated`](../../app/host/test_appeals.py#L115). Covers disabled by default and blog host isolated. Inputs: `self`. Calls `override_settings`, `self.assertEqual`, `self.client.get`, `self.api`.
- [`AppealTests.test_oauth_state_mismatch_and_replay`](../../app/host/test_appeals.py#L121). Covers oauth state mismatch and replay. Inputs: `self`. Calls `self.client.get`, `parse_qs`, `urlsplit`, `patch`.
- [`AppealTests.test_private_submission_ownership_csrf_and_duplicate`](../../app/host/test_appeals.py#L137). Covers private submission ownership csrf and duplicate. Inputs: `self`. Calls `self.case`, `self.applicant`, `self.assertNotContains`, `browser.get`.
- [`AppealTests.test_case_ingestion_idempotency_and_owner_notification_contract`](../../app/host/test_appeals.py#L150). Covers case ingestion idempotency and owner notification contract. Inputs: `self`. Calls `timezone.now`, `self.assertEqual`, `self.api`, `self.assertTrue`.
- [`AppealTests.test_owner_needs_mfa_and_second_reviewer_is_independent`](../../app/host/test_appeals.py#L173). Covers owner needs mfa and second reviewer is independent. Inputs: `self`. Calls `self.submit`, `self.case`, `DiscordAppeal.objects.get`, `self.assertEqual`.
- [`AppealTests.test_manual_case_requires_verification_and_fallback`](../../app/host/test_appeals.py#L191). Covers manual case requires verification and fallback. Inputs: `self`. Calls `self.submit`, `DiscordAppeal.objects.get`, `self.reviewer`, `self.assertEqual`.
- [`AppealTests.test_expired_notice_becomes_uncertain_without_resend`](../../app/host/test_appeals.py#L209). Covers expired notice becomes uncertain without resend. Inputs: `self`. Calls `self.submit`, `self.api`, `DiscordAppealNotice.objects.filter`, `timezone.now`.
- [`AppealTests.test_fallback_after_second_reviewer_is_removed_keeps_initial_review`](../../app/host/test_appeals.py#L218). Covers fallback after second reviewer is removed keeps initial review. Inputs: `self`. Calls `self.submit`, `self.case`, `DiscordAppeal.objects.get`, `self.reviewer`.
- [`AppealTests.test_final_independent_acceptance_queues_one_matching_unban`](../../app/host/test_appeals.py#L232). Covers final independent acceptance queues one matching unban. Inputs: `self`. Calls `self.submit`, `self.case`, `DiscordAppeal.objects.get`, `self.reviewer`.
- [`AppealTests.test_denied_and_superseded_cases_never_queue_unban`](../../app/host/test_appeals.py#L248). Covers denied and superseded cases never queue unban. Inputs: `self`. Calls `self.submit`, `self.case`, `DiscordAppeal.objects.get`, `self.reviewer`.

## [app/host/test_blog.py](../../app/host/test_blog.py)

- [`BlogTests.member_client`](../../app/host/test_blog.py#L12) Inputs: `self, staff=False, mfa=False, csrf=False`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`, `Client`.
- [`BlogTests.public_get`](../../app/host/test_blog.py#L26) Inputs: `self, path, **query`. Calls `self.client.get`.
- [`BlogTests.test_public_host_isolation`](../../app/host/test_blog.py#L29). Covers public host isolation. Inputs: `self`. Calls `self.assertContains`, `self.public_get`, `self.subTest`, `self.assertEqual`.
- [`BlogTests.test_drafts_future_posts_and_category_do_not_leak`](../../app/host/test_blog.py#L37). Covers drafts future posts and category do not leak. Inputs: `self`. Calls `timezone.now`, `BlogPost.objects.create`, `timedelta`, `self.assertEqual`.
- [`BlogTests.test_discovery_assets_and_search_follow_publication`](../../app/host/test_blog.py#L65). Covers discovery assets and search follow publication. Inputs: `self`. Calls `self.public_get`, `self.assertNotContains`, `self.assertContains`, `timezone.now`.
- [`BlogTests.test_private_editor_access`](../../app/host/test_blog.py#L88). Covers private editor access. Inputs: `self`. Calls `self.assertRedirects`, `self.client.get`, `self.member_client`, `owner_without_mfa.get`.
- [`BlogTests.test_owner_csrf_publish_and_unpublish`](../../app/host/test_blog.py#L98). Covers owner csrf publish and unpublish. Inputs: `self`. Calls `self.member_client`, `self.assertEqual`, `owner.get`, `owner.post`.
- [`BlogTests.test_colliding_long_titles_leave_space_for_suffix`](../../app/host/test_blog.py#L117). Covers colliding long titles leave space for suffix. Inputs: `self`. Calls `available_slug`, `BlogPost.objects.create`, `self.assertEqual`.

## [app/host/test_bot_dashboard.py](../../app/host/test_bot_dashboard.py)

- [`DashboardTests.login`](../../app/host/test_bot_dashboard.py#L15) Inputs: `self, staff=True, mfa=True`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`, `self.client.force_login`.
- [`DashboardTests.api`](../../app/host/test_bot_dashboard.py#L24) Inputs: `self, key=CONFIG, guild=GUILD`. Calls `self.client.post`.
- [`DashboardTests.test_owner_and_mfa_required`](../../app/host/test_bot_dashboard.py#L28). Covers owner and mfa required. Inputs: `self`. Calls `self.login`, `self.assertEqual`, `self.client.get`.
- [`DashboardTests.test_missing_mfa`](../../app/host/test_bot_dashboard.py#L32). Covers missing mfa. Inputs: `self`. Calls `self.login`, `self.assertEqual`, `self.client.get`.
- [`DashboardTests.test_key_scope_and_guild`](../../app/host/test_bot_dashboard.py#L36). Covers key scope and guild. Inputs: `self`. Calls `self.assertEqual`, `self.api`, `response.json`, `defaults`.
- [`DashboardTests.test_owner_updates_config`](../../app/host/test_bot_dashboard.py#L44). Covers owner updates config. Inputs: `self`. Calls `self.login`, `self.assertContains`, `self.client.get`, `self.client.post`.
- [`DashboardTests.test_csrf_required`](../../app/host/test_bot_dashboard.py#L57). Covers csrf required. Inputs: `self`. Calls `self.login`, `Client`, `self.assertEqual`, `client.post`.
- [`DashboardTests.test_invalid_config_not_applied`](../../app/host/test_bot_dashboard.py#L63). Covers invalid config not applied. Inputs: `self`. Calls `self.login`, `self.client.post`, `self.assertEqual`, `self.assertNotContains`.

## [app/host/test_discord_bridge.py](../../app/host/test_discord_bridge.py)

- [`DiscordBridgeTests.setUp`](../../app/host/test_discord_bridge.py#L25) Inputs: `self`. Calls `self.create_member`, `Client`.
- [`DiscordBridgeTests.create_member`](../../app/host/test_discord_bridge.py#L31) Inputs: `self, handle, staff=False`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`.
- [`DiscordBridgeTests.login`](../../app/host/test_discord_bridge.py#L35) Inputs: `self, member, mfa=False`. Calls `self.web.force_login`, `session.save`.
- [`DiscordBridgeTests.api`](../../app/host/test_discord_bridge.py#L42) Inputs: `self, action, *, publisher=False, key=None, host='testserver', **data`. Calls `self.client.post`.
- [`DiscordBridgeTests.set_channel`](../../app/host/test_discord_bridge.py#L52) Inputs: `self, channel=CHANNEL`. Calls `DiscordAccount.objects.get_or_create`, `self.api`, `self.assertEqual`.
- [`DiscordBridgeTests.post`](../../app/host/test_discord_bridge.py#L57) Inputs: `self, slug, published_at=None`. Calls `BlogPost.objects.create`.
- [`DiscordBridgeTests.test_disabled_and_cross_host_routes`](../../app/host/test_discord_bridge.py#L66). Covers disabled and cross host routes. Inputs: `self`. Calls `self.assertEqual`, `self.api`, `override_settings`.
- [`DiscordBridgeTests.test_tokens_are_scope_bound_and_other_guilds_fail`](../../app/host/test_discord_bridge.py#L71). Covers tokens are scope bound and other guilds fail. Inputs: `self`. Calls `self.assertEqual`, `self.api`.
- [`DiscordBridgeTests.test_link_once_and_unlink`](../../app/host/test_discord_bridge.py#L76). Covers link once and unlink. Inputs: `self`. Calls `self.login`, `self.web.post`, `self.assertNotContains`, `self.web.get`.
- [`DiscordBridgeTests.test_session_rotation_invalidates_pending_code`](../../app/host/test_discord_bridge.py#L86). Covers session rotation invalidates pending code. Inputs: `self`. Calls `self.login`, `self.web.post`, `Member.objects.filter`, `self.assertEqual`.
- [`DiscordBridgeTests.test_storage_cannot_be_read_by_supplying_a_different_member`](../../app/host/test_discord_bridge.py#L92). Covers storage cannot be read by supplying a different member. Inputs: `self`. Calls `DiscordAccount.objects.create`, `Media.objects.create`, `self.api`, `self.assertEqual`.
- [`DiscordBridgeTests.test_website_channel_requires_owner_mfa_and_csrf`](../../app/host/test_discord_bridge.py#L106). Covers website channel requires owner mfa and csrf. Inputs: `self`. Calls `self.login`, `self.assertEqual`, `self.web.post`, `self.assertRedirects`.
- [`DiscordBridgeTests.test_existing_publish_flow_queues_only_one_notice`](../../app/host/test_discord_bridge.py#L119). Covers existing publish flow queues only one notice. Inputs: `self`. Calls `self.set_channel`, `self.login`, `self.web.post`, `self.assertEqual`.
- [`DiscordBridgeTests.test_notice_carries_only_public_post_data_and_receipt_is_single_use`](../../app/host/test_discord_bridge.py#L136). Covers notice carries only public post data and receipt is single use. Inputs: `self`. Calls `self.set_channel`, `self.post`, `timezone.now`, `timedelta`.
- [`DiscordBridgeTests.test_old_channel_jobs_cancel_and_uncertain_delivery_is_not_retried`](../../app/host/test_discord_bridge.py#L171). Covers old channel jobs cancel and uncertain delivery is not retried. Inputs: `self`. Calls `self.set_channel`, `queue_announcement`, `self.post`, `timezone.now`.
- [`DiscordBridgeTests.test_channel_change_and_unpublish_cancel_claimed_notices`](../../app/host/test_discord_bridge.py#L188). Covers channel change and unpublish cancel claimed notices. Inputs: `self`. Calls `self.set_channel`, `self.post`, `timezone.now`, `queue_announcement`.
- [`DiscordBridgeTests.test_session_rotation_revokes_existing_discord_access`](../../app/host/test_discord_bridge.py#L210). Covers session rotation revokes existing discord access. Inputs: `self`. Calls `DiscordAccount.objects.create`, `self.assertEqual`, `self.api`, `Member.objects.filter`.
- [`DiscordBridgeTests.test_invalid_channel_keeps_owner_on_settings_page`](../../app/host/test_discord_bridge.py#L216). Covers invalid channel keeps owner on settings page. Inputs: `self`. Calls `self.login`, `self.web.post`, `self.assertContains`.

## [app/host/test_discord_owner.py](../../app/host/test_discord_owner.py)

- [`DiscordOwnerTests.setUp`](../../app/host/test_discord_owner.py#L25) Inputs: `self`. Calls `get_user_model`, `user_model.objects.create_user`, `Member.objects.create`, `timezone.now`.
- [`DiscordOwnerTests.rpc`](../../app/host/test_discord_owner.py#L34) Inputs: `self, action, user_id=OWNER, **data`. Calls `self.client.post`.
- [`DiscordOwnerTests.request_code`](../../app/host/test_discord_owner.py#L42) Inputs: `self, action, **data`. Calls `self.rpc`, `self.assertEqual`, `re.search`, `self.assertNotContains`.
- [`DiscordOwnerTests.test_invite_requires_code_and_is_only_created_once`](../../app/host/test_discord_owner.py#L52). Covers invite requires code and is only created once. Inputs: `self`. Calls `self.rpc`, `self.assertEqual`, `self.request_code`, `self.assertFalse`.
- [`DiscordOwnerTests.test_different_linked_staff_id_cannot_use_owner_actions`](../../app/host/test_discord_owner.py#L65). Covers different linked staff id cannot use owner actions. Inputs: `self`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`, `DiscordAccount.objects.create`.
- [`DiscordOwnerTests.test_unset_id_fails_closed_and_changing_it_invalidates_old_owner_code`](../../app/host/test_discord_owner.py#L75). Covers unset id fails closed and changing it invalidates old owner code. Inputs: `self`. Calls `self.request_code`, `override_settings`, `self.assertEqual`, `self.rpc`.
- [`DiscordOwnerTests.test_wrong_codes_expire_after_five_attempts`](../../app/host/test_discord_owner.py#L85). Covers wrong codes expire after five attempts. Inputs: `self`. Calls `self.request_code`, `range`, `self.assertEqual`, `self.rpc`.
- [`DiscordOwnerTests.test_expired_code_cannot_suspend`](../../app/host/test_discord_owner.py#L95). Covers expired code cannot suspend. Inputs: `self`. Calls `self.request_code`, `DiscordOwnerApproval.objects.update`, `timezone.now`, `timedelta`.
- [`DiscordOwnerTests.test_deletion_disables_share_and_defers_purge`](../../app/host/test_discord_owner.py#L102). Covers deletion disables share and defers purge. Inputs: `self`. Calls `Media.objects.create`, `UploadKey.objects.create`, `self.request_code`, `self.assertEqual`.
- [`DiscordOwnerTests.test_restore_preserves_private_files_and_keeps_old_links_off`](../../app/host/test_discord_owner.py#L130). Covers restore preserves private files and keeps old links off. Inputs: `self`. Calls `Media.objects.create`, `change_access`, `self.request_code`, `self.assertEqual`.
- [`DiscordOwnerTests.test_target_change_invalidates_pending_owner_approval`](../../app/host/test_discord_owner.py#L145). Covers target change invalidates pending owner approval. Inputs: `self`. Calls `self.request_code`, `change_access`, `self.assertEqual`, `self.rpc`.
- [`DiscordOwnerTests.test_failed_blob_cleanup_keeps_retry_record_and_charges_quota`](../../app/host/test_discord_owner.py#L154). Covers failed blob cleanup keeps retry record and charges quota. Inputs: `self`. Calls `self.target.user.save`, `timezone.now`, `self.target.save`, `Media.objects.create`.

## [app/host/test_login_progress.py](../../app/host/test_login_progress.py)

- [`LoginProgressTests.nonce`](../../app/host/test_login_progress.py#L10) Inputs: `self, response`. Calls `self.assertIn`, `re.fullmatch`, `re.escape`, `self.assertIsNotNone`.
- [`LoginProgressTests.test_login_preserves_native_form_and_rotates_script_nonce`](../../app/host/test_login_progress.py#L19). Covers login preserves native form and rotates script nonce. Inputs: `self`. Calls `self.client.get`, `reverse`, `self.assertContains`, `self.assertNotEqual`.
- [`LoginProgressTests.test_login_error_keeps_the_same_fallback_and_fresh_progress`](../../app/host/test_login_progress.py#L26). Covers login error keeps the same fallback and fresh progress. Inputs: `self`. Calls `self.client.post`, `reverse`, `self.assertContains`, `self.nonce`.
- [`LoginProgressTests.test_signup_does_not_gain_script_permission`](../../app/host/test_login_progress.py#L33). Covers signup does not gain script permission. Inputs: `self`. Calls `self.client.get`, `reverse`, `self.assertEqual`, `self.assertNotContains`.

## [app/host/test_preferences.py](../../app/host/test_preferences.py)

- [`PreferenceTests.setUp`](../../app/host/test_preferences.py#L17) Inputs: `self`. Calls `self.member`, `self.sign_in`, `Media.objects.create`.
- [`PreferenceTests.member`](../../app/host/test_preferences.py#L37) Inputs: `self, email, handle`. Calls `User.objects.create_user`, `Member.objects.create`, `timezone.now`.
- [`PreferenceTests.sign_in`](../../app/host/test_preferences.py#L41) Inputs: `self, member`. Calls `Client`, `self.assertEqual`, `client.post`.
- [`PreferenceTests.start_change`](../../app/host/test_preferences.py#L49) Inputs: `self, email='alice-new@example.test', password=PASSWORD`. Calls `self.client.post`.
- [`PreferenceTests.change_link`](../../app/host/test_preferences.py#L54) Inputs: `self`. Calls `urlsplit`, `re.search`.
- [`PreferenceTests.test_settings_access_and_registry`](../../app/host/test_preferences.py#L57). Covers settings access and registry. Inputs: `self`. Calls `self.assertRedirects`, `Client`, `self.client.get`, `self.assertContains`.
- [`PreferenceTests.test_member_embed_isolated_and_escaped`](../../app/host/test_preferences.py#L68). Covers member embed isolated and escaped. Inputs: `self`. Calls `self.assertContains`, `Client`, `self.assertEqual`, `self.client.post`.
- [`PreferenceTests.test_email_change_security_and_session_revocation`](../../app/host/test_preferences.py#L100). Covers email change security and session revocation. Inputs: `self`. Calls `self.sign_in`, `self.assertEqual`, `self.start_change`, `self.assertContains`.
- [`PreferenceTests.test_expired_cancelled_and_password_changed_tokens`](../../app/host/test_preferences.py#L133). Covers expired cancelled and password changed tokens. Inputs: `self`. Calls `self.start_change`, `self.change_link`, `PendingEmailChange.objects.update`, `timezone.now`.
- [`PreferenceTests.test_password_reset_rolling_cooldown_and_generic_responses`](../../app/host/test_preferences.py#L155). Covers password reset rolling cooldown and generic responses. Inputs: `self`. Calls `Client`, `reset`, `self.assertEqual`, `RateBucket.objects.update`.
- [`PreferenceTests.test_password_reset_rolling_cooldown_and_generic_responses.reset`](../../app/host/test_preferences.py#L158) Inputs: `address, ip`. Calls `client.post`.

## [app/host/tests.py](../../app/host/tests.py)

- [`WorkflowTests.setUp`](../../app/host/tests.py#L29) Inputs: `self`. Calls `tempfile.TemporaryDirectory`, `self.addCleanup`, `override_settings`, `Path`.
- [`WorkflowTests.make_member`](../../app/host/tests.py#L41) Inputs: `self, email, staff=False`. Calls `User.objects.create_user`, `Member.objects.create`, `timezone.now`.
- [`WorkflowTests.sign_in`](../../app/host/tests.py#L45) Inputs: `self, client, user, **kwargs`. Calls `client.post`.
- [`WorkflowTests.png`](../../app/host/tests.py#L48) Inputs: `self`. Calls `io.BytesIO`, `Image.new`, `SimpleUploadedFile`, `out.getvalue`.
- [`WorkflowTests.issue`](../../app/host/tests.py#L53) Inputs: `self, site`. Calls `json.loads`, `site.post`, `self.assertEqual`, `self.assertNotEqual`.
- [`WorkflowTests.upload`](../../app/host/tests.py#L62) Inputs: `self, token, file=None`. Calls `Client`, `self.png`.
- [`WorkflowTests.test_invite_verification_is_single_use_and_password_is_salted`](../../app/host/tests.py#L67). Covers invite verification is single use and password is salted. Inputs: `self`. Calls `new_secret`, `Invite.objects.create`, `digest`, `timezone.now`.
- [`WorkflowTests.test_private_link_explicit_public_share_unshare_and_revocation`](../../app/host/tests.py#L99). Covers private link explicit public share unshare and revocation. Inputs: `self`. Calls `self.issue`, `self.upload`, `self.assertEqual`, `urlsplit`.
- [`WorkflowTests.test_limits_and_no_browser_cookie_upload`](../../app/host/tests.py#L129). Covers limits and no browser cookie upload. Inputs: `self`. Calls `self.issue`, `self.assertEqual`, `self.site.post`, `self.png`.
- [`WorkflowTests.test_admin_requires_mfa_and_logs_inspections`](../../app/host/tests.py#L144). Covers admin requires mfa and logs inspections. Inputs: `self`. Calls `pyotp.random_base32`, `Fernet`, `secret.encode`, `self.owner.save`.
- [`WorkflowTests.test_csrf_and_suspension`](../../app/host/tests.py#L167). Covers csrf and suspension. Inputs: `self`. Calls `Client`, `self.sign_in`, `self.assertEqual`, `browser.post`.
- [`WorkflowTests.test_member_slots_and_owner_quota`](../../app/host/tests.py#L184). Covers member slots and owner quota. Inputs: `self`. Calls `self.assertEqual`, `Fernet`, `pyotp.random_base32`, `self.owner.save`.
- [`WorkflowTests.test_username_invite_only_and_password_reset`](../../app/host/tests.py#L243). Covers username invite only and password reset. Inputs: `self`. Calls `new_secret`, `self.assertEqual`, `Client`, `self.alice.save`.
- [`WorkflowTests.test_member_and_owner_components_and_security_headers`](../../app/host/tests.py#L281). Covers member and owner components and security headers. Inputs: `self`. Calls `self.site.get`, `self.assertContains`, `self.assertNotContains`, `self.assertIn`.
- [`WorkflowTests.test_gallery_with_upload_retains_native_delete_confirmation_and_sharing`](../../app/host/tests.py#L305). Covers gallery with upload retains native delete confirmation and sharing. Inputs: `self`. Calls `self.upload`, `self.issue`, `self.site.get`, `self.assertContains`.
- [`RegistryUITests.test_anonymous_forms_render_registry_slots`](../../app/host/tests.py#L317). Covers anonymous forms render registry slots. Inputs: `self`. Calls `Client`, `client.get`, `self.assertEqual`, `self.assertContains`.

## [app/moderation/tests.py](../../app/moderation/tests.py)

- [`ModerationTests.api`](../../app/moderation/tests.py#L27) Inputs: `self, endpoint, *, key=KEY, client=None, **data`.
- [`ModerationTests.record`](../../app/moderation/tests.py#L35) Inputs: `self, number=1, **changes`. Calls `self.api`.
- [`ModerationTests.login`](../../app/moderation/tests.py#L43) Inputs: `self, staff=True, mfa=True`. Calls `get_user_model`, `Member.objects.create`, `timezone.now`, `self.client.force_login`.
- [`ModerationTests.unban`](../../app/moderation/tests.py#L52) Inputs: `self, number=1, confirm='yes', client=None`.
- [`ModerationTests.test_private_pages_require_owner_and_mfa`](../../app/moderation/tests.py#L55). Covers private pages require owner and mfa. Inputs: `self`. Calls `self.assertRedirects`, `self.client.get`, `self.login`, `self.assertEqual`.
- [`ModerationTests.test_staff_without_mfa_cannot_read_or_queue`](../../app/moderation/tests.py#L62). Covers staff without mfa cannot read or queue. Inputs: `self`. Calls `self.login`, `self.assertRedirects`, `self.client.get`, `self.assertEqual`.
- [`ModerationTests.test_unban_confirmation_and_csrf_are_required`](../../app/moderation/tests.py#L68). Covers unban confirmation and csrf are required. Inputs: `self`. Calls `self.assertEqual`, `self.record`, `self.login`, `self.unban`.
- [`ModerationTests.test_api_is_post_only_and_scoped_to_a_distinct_key_and_server`](../../app/moderation/tests.py#L78). Covers api is post only and scoped to a distinct key and server. Inputs: `self`. Calls `self.assertEqual`, `self.client.get`, `self.api`, `self.settings`.
- [`ModerationTests.test_record_schema_revision_and_case_identity`](../../app/moderation/tests.py#L93). Covers record schema revision and case identity. Inputs: `self`. Calls `self.assertEqual`, `self.record`, `ModerationCase.objects.get`, `self.assertFalse`.
- [`ModerationTests.test_filters_and_shadcn_html_escaped`](../../app/moderation/tests.py#L110). Covers filters and shadcn html escaped. Inputs: `self`. Calls `self.record`, `self.login`, `self.assertContains`, `self.client.get`.
- [`ModerationTests.test_only_latest_applied_ban_in_scope_can_be_queued`](../../app/moderation/tests.py#L125). Covers only latest applied ban in scope can be queued. Inputs: `self`. Calls `self.record`, `self.login`, `self.assertEqual`, `self.unban`.
- [`ModerationTests.test_claim_and_ack_are_single_delivery_and_idempotent`](../../app/moderation/tests.py#L142). Covers claim and ack are single delivery and idempotent. Inputs: `self`. Calls `self.record`, `self.login`, `self.unban`, `self.api`.
- [`ModerationTests.test_expired_claim_is_uncertain_and_never_replayed`](../../app/moderation/tests.py#L161). Covers expired claim is uncertain and never replayed. Inputs: `self`. Calls `self.record`, `self.login`, `self.unban`, `self.api`.
- [`ModerationTests.test_new_case_makes_previously_queued_job_stale`](../../app/moderation/tests.py#L176). Covers new case makes previously queued job stale. Inputs: `self`. Calls `self.record`, `self.login`, `self.unban`, `self.assertEqual`.

## [edge/check-edge.py](../../edge/check-edge.py)

Checks local proxy responses and security headers against the expected staging configuration.

- [`request`](../../edge/check-edge.py#L12) Inputs: `host, path='/', *, tls=True, method='GET', headers=None`. Calls `http.client.HTTPConnection`, `socket.create_connection`, `ctx.wrap_socket`, `conn.request`.

## [edge/perf-test.py](../../edge/perf-test.py)

Starts a local fixture and compares the built asset responses. It does not benchmark the VPS.

- [`App.do_GET`](../../edge/perf-test.py#L18) Inputs: `self`. Calls `self.send_response`, `self.send_header`, `self.end_headers`, `self.wfile.write`.
- [`free_port`](../../edge/perf-test.py#L26) No declared inputs. Calls `socket`, `sock.bind`, `sock.getsockname`.
- [`fetch`](../../edge/perf-test.py#L32) Inputs: `port, path, **headers`. Calls `HTTPConnection`, `conn.request`, `conn.getresponse`, `response.read`.

## [home/scripts/media-components.jsx](../../home/scripts/media-components.jsx)

Renders the shared React UI attributes used by the Django templates.

- [`Object.entries(variants).map callback`](../../home/scripts/media-components.jsx#L35) Inputs: `[name, component]`. Entry point: `Object.entries(variants).map(([name, component]) => {`.
- [`Object.entries(variants).map callback.[...opening.matchAll(/([\w-]+)="([^"]*)"/g)].map callback`](../../home/scripts/media-components.jsx#L39) Inputs: `[, k, v]`. Entry point: `[...opening.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, k, v]) => [k, v]),`.

## [home/tests/clips.test.js](../../home/tests/clips.test.js)

- [`test callback`](../../home/tests/clips.test.js#L6) No declared inputs. Entry point: `test('clip catalog contains 32 unique IDs and exact Medal URLs', () => {`.
- [`test callback.clips.map callback`](../../home/tests/clips.test.js#L8) Inputs: `clip`. Entry point: `assert.equal(new Set(clips.map((clip) => clip.id)).size, clips.length)`.
- [`test callback`](../../home/tests/clips.test.js#L17) No declared inputs. Entry point: `test('six unique clips are selected without mutating the catalog', () => {`.
- [`test callback.clips.map callback`](../../home/tests/clips.test.js#L18) Inputs: `clip`. Entry point: `const ids = clips.map((clip) => clip.id)`.
- [`test callback.selectFeaturedClips callback`](../../home/tests/clips.test.js#L19) No declared inputs. Entry point: `const first = selectFeaturedClips(() => 0.1).map((clip) => clip.id)`.
- [`test callback.selectFeaturedClips(() => 0.1).map callback`](../../home/tests/clips.test.js#L19) Inputs: `clip`. Entry point: `const first = selectFeaturedClips(() => 0.1).map((clip) => clip.id)`.
- [`test callback.selectFeaturedClips callback`](../../home/tests/clips.test.js#L20) No declared inputs. Entry point: `const second = selectFeaturedClips(() => 0.9).map((clip) => clip.id)`.
- [`test callback.selectFeaturedClips(() => 0.9).map callback`](../../home/tests/clips.test.js#L20) Inputs: `clip`. Entry point: `const second = selectFeaturedClips(() => 0.9).map((clip) => clip.id)`.
- [`test callback.clips.map callback`](../../home/tests/clips.test.js#L25) Inputs: `clip`. Entry point: `clips.map((clip) => clip.id),`.
- [`test callback`](../../home/tests/clips.test.js#L30) No declared inputs. Entry point: `test('rotation covers every clip before recycling and never repeats consecutive visits', () => {`.
- [`test callback.rotation.lastVisit.every callback`](../../home/tests/clips.test.js#L38) Inputs: `id`. Entry point: `assert.ok(rotation.lastVisit.every((id) => !previous?.lastVisit.includes(id)))`.
- [`test callback`](../../home/tests/clips.test.js#L44) No declared inputs. Entry point: `test('storage persists a rotation across page loads', () => {`.
- [`test callback.getItem`](../../home/tests/clips.test.js#L47) Inputs: `key`. Entry point: `getItem: (key) => values.get(key),`.
- [`test callback.setItem`](../../home/tests/clips.test.js#L48) Inputs: `key, value`. Entry point: `setItem: (key, value) => values.set(key, value),`.
- [`test callback.Array.from callback`](../../home/tests/clips.test.js#L50) No declared inputs. Entry point: `const visits = Array.from({ length: 6 }, () => selectFeaturedClips(Math.random, storage))`.
- [`test callback.visits.flat().map callback`](../../home/tests/clips.test.js#L51) Inputs: `clip`. Entry point: `assert.equal(new Set(visits.flat().map((clip) => clip.id)).size, 32)`.
- [`test callback.visits[index].every callback`](../../home/tests/clips.test.js#L53) Inputs: `clip`. Entry point: `assert.ok(visits[index].every((clip) => !visits[index - 1].includes(clip)))`.
- [`test callback`](../../home/tests/clips.test.js#L57) No declared inputs. Entry point: `test('rotation recovers from corrupt or unavailable browser storage', () => {`.
- [`test callback.getItem`](../../home/tests/clips.test.js#L59) No declared inputs. Entry point: `{ getItem: () => '{', setItem: () => {} },`.
- [`test callback.setItem`](../../home/tests/clips.test.js#L59) No declared inputs. Entry point: `{ getItem: () => '{', setItem: () => {} },`.
- [`test callback.getItem`](../../home/tests/clips.test.js#L60) No declared inputs. Entry point: `{ getItem: () => '{"remaining":["unknown",null],"lastVisit":null}', setItem: () => {} },`.
- [`test callback.setItem`](../../home/tests/clips.test.js#L60) No declared inputs. Entry point: `{ getItem: () => '{"remaining":["unknown",null],"lastVisit":null}', setItem: () => {} },`.
- [`test callback.getItem`](../../home/tests/clips.test.js#L62) No declared inputs. Entry point: `getItem: () => {`.
- [`test callback.setItem`](../../home/tests/clips.test.js#L65) No declared inputs. Entry point: `setItem: () => {`.

## [home/tests/radio-engine.test.js](../../home/tests/radio-engine.test.js)

- [`AudioStub.constructor`](../../home/tests/radio-engine.test.js#L6) No declared inputs. Entry point: `constructor() {`.
- [`AudioStub.fire`](../../home/tests/radio-engine.test.js#L18) Inputs: `event`. Entry point: `fire(event) {`.
- [`AudioStub.play`](../../home/tests/radio-engine.test.js#L21) No declared inputs. Entry point: `play() {`.
- [`AudioStub.play.inline callback`](../../home/tests/radio-engine.test.js#L26) Inputs: `resolve`. Entry point: `return new Promise((resolve) => {`.
- [`AudioStub.play.inline callback.inline callback`](../../home/tests/radio-engine.test.js#L27) No declared inputs. Entry point: `this.finishPlay = () => {`.
- [`AudioStub.pause`](../../home/tests/radio-engine.test.js#L40) No declared inputs. Entry point: `pause() {`.
- [`AudioStub.load`](../../home/tests/radio-engine.test.js#L45) No declared inputs. Entry point: `load() {`.
- [`AudioStub.removeAttribute`](../../home/tests/radio-engine.test.js#L51) No declared inputs. Entry point: `removeAttribute() {`.
- [`AudioStub.end`](../../home/tests/radio-engine.test.js#L54) No declared inputs. Entry point: `end() {`.
- [`settle`](../../home/tests/radio-engine.test.js#L66) No declared inputs. Entry point: `const settle = () => new Promise((resolve) => setImmediate(resolve))`.
- [`settle.inline callback`](../../home/tests/radio-engine.test.js#L66) Inputs: `resolve`. Entry point: `const settle = () => new Promise((resolve) => setImmediate(resolve))`.
- [`create`](../../home/tests/radio-engine.test.js#L67) Inputs: `claim`. Entry point: `function create(claim) {`.
- [`create.inline callback`](../../home/tests/radio-engine.test.js#L73) Inputs: `s`. Entry point: `(s) => (snapshot = s),`.
- [`create.inline callback`](../../home/tests/radio-engine.test.js#L75) No declared inputs. Entry point: `() => 0.6,`.
- [`create.state`](../../home/tests/radio-engine.test.js#L80) No declared inputs. Entry point: `get state() {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L85) No declared inputs. Entry point: `test('single element, default 20% volume, autoplay, pause and resume', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L100) No declared inputs. Entry point: `test('manual pause cancels a pending play promise and late play event', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L111) No declared inputs. Entry point: `test('blocked autoplay only retries once then respects pause', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L126) No declared inputs. Entry point: `test('next and shuffle never resume paused playback, retain same audio element', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L144) No declared inputs. Entry point: `test('completed track advances automatically and manual pause blocks stale ended event', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L158) No declared inputs. Entry point: `test('rapid track changes cannot reactivate after explicit pause', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L174) No declared inputs. Entry point: `test('two coordinated engines hand off sound without overlap', async () => {`.
- [`test callback.create callback`](../../home/tests/radio-engine.test.js#L176) No declared inputs. Entry point: `x = create(() => y?.r.pause())`.
- [`test callback.create callback`](../../home/tests/radio-engine.test.js#L177) No declared inputs. Entry point: `y = create(() => x.r.pause())`.
- [`test callback`](../../home/tests/radio-engine.test.js#L189) No declared inputs. Entry point: `test('volume, mute and seek work without starting a paused track', () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L200) No declared inputs. Entry point: `test('clip suspension resumes the same song at the same position', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L217) No declared inputs. Entry point: `test('closing a clip never restarts manually paused music', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L228) No declared inputs. Entry point: `test('another tab claiming sound while clip is open cancels resume', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L238) No declared inputs. Entry point: `test('clip dismiss can recover autoplay blocked on initial visit', async () => {`.
- [`test callback`](../../home/tests/radio-engine.test.js#L250) No declared inputs. Entry point: `test('verified track duration takes priority over incorrect mobile metadata', () => {`.
- [`test callback.inline callback`](../../home/tests/radio-engine.test.js#L256) No declared inputs. Entry point: `() => {},`.
- [`test callback.inline callback`](../../home/tests/radio-engine.test.js#L258) No declared inputs. Entry point: `() => 0,`.
- [`test callback`](../../home/tests/radio-engine.test.js#L271) No declared inputs. Entry point: `test('verified durations switch with the track instead of stale browser metadata', () => {`.
- [`test callback.inline callback`](../../home/tests/radio-engine.test.js#L280) No declared inputs. Entry point: `() => {},`.
- [`test callback.inline callback`](../../home/tests/radio-engine.test.js#L282) No declared inputs. Entry point: `() => 0.9,`.

## [home/tests/spectrum.test.js](../../home/tests/spectrum.test.js)

- [`test callback`](../../home/tests/spectrum.test.js#L5) No declared inputs. Entry point: `test('spectrum density follows slot width within drawing limits', () => {`.
- [`test callback`](../../home/tests/spectrum.test.js#L11) No declared inputs. Entry point: `test('spectrum is silent at zero and responsive to frequency peaks', () => {`.
- [`test callback.bands.every callback`](../../home/tests/spectrum.test.js#L15) Inputs: `v`. Entry point: `assert.ok(bands.every((v) => v === 0))`.
- [`test callback.bands.some callback`](../../home/tests/spectrum.test.js#L18) Inputs: `v`. Entry point: `assert.ok(bands.some((v) => v > 0.5))`.
- [`test callback.bands.every callback`](../../home/tests/spectrum.test.js#L19) Inputs: `v`. Entry point: `assert.ok(bands.every((v) => Number.isFinite(v) && v >= 0 && v <= 1))`.

## [home/tests/wave-energy.test.js](../../home/tests/wave-energy.test.js)

- [`test callback`](../../home/tests/wave-energy.test.js#L7) No declared inputs. Entry point: `test('the background follows playback position and interpolates gently', () => {`.
- [`test callback`](../../home/tests/wave-energy.test.js#L16) No declared inputs. Entry point: `test('each shipped track has bounded, nonconstant measured energy for its duration', () => {`.
- [`test callback.levels.every callback`](../../home/tests/wave-energy.test.js#L20) Inputs: `sample`. Entry point: `assert.ok(levels.every((sample) => Number.isInteger(sample) && sample >= 0 && sample <= 100))`.
