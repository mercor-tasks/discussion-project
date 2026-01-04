This is a discussion forum application where users can post some content (text-only) and comment (text-only) on post.
Following are the objects this application works with

- SiteUser: The users of this app.
- Post: A post can be created by an user.
- Comment: A comment can be created by an user, and must be tied to a specific post. When a post is deleted, all it's comments get deleted. When an user is deleted, all it's comments get deleted. However, when an user tries to delete a comment manually, that should soft delete the comment instead (set `is_deleted_by_user` to true).
- PostVote: Any user can upvote/downvote a post.
- CommentVote: Any user can upvote/downvote a comment.

---

We need to implement a fetch threads API with following details.
Endpoint: /threads
method: GET
Request params: commentId (as a number/numeric string)

The response should contain the complete thread starting that comment level. It should include all it's children (both direct and deeper layers) in a nested manner. The order of the children in a certain level does not matter. For the soft deleted comments, only two attributes should be present ("deleted": true) and the children attribute, this holds for the starting comment as well. Following is the format of response how a success response should look like.
Response body

```json
{
    "content": "<comment_content>",
    "commentor": "<commentor_username>",
    "children": [
        {
            "content": "<child1_comment_content>",
            "commentor": "<child1_commentor_username>",
            "children": [
                {...},
                ...
            ]
        },
        {
            "content": "<child2_comment_content>",
            "commentor": "<child2_commentor_username>",
            "children": [
                ...
            ]
        },
        {
            "deleted": true,
            "children": [
                ...
            ]
        }
        ...
    ]
}
```

It's guranteed that the response size won't go beyond 1 MB, and the API implementation shouldn't worry about limiting the depth or number of children it should show.
Other than basic sanity check of commentId being non-empty, the API should have a validation that the comment exists with commentId provided, else it should return a 404. Add appropriate error messages in case of validation failure scenarios.
